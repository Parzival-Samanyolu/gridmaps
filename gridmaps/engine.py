"""Orchestration: run a JobSpec into rows, with resume + block recovery.

run_job(job, on_progress) is the single entrypoint and the future SaaS worker
seam: JobSpec in, list[dict] rows out, progress streamed via a callback.
"""
from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

from .browser import new_browser, scrape_search
from .dedup import norm_key
from .enrich import enrich_rows
from .errors import Blocked
from .job import JobSpec
from .output import read_existing_csv, write_csv, write_outputs
from .parser import parse_card

# Escalating cooldowns after a detected block: 15, 30, 60, 60, 120 minutes.
COOLDOWNS = [900, 1800, 3600, 3600, 7200]
CONSEC_ZERO_TRIP = 12


def with_location(addr: str, location: str) -> str:
    """Idempotently append ", {location}" to an address.

    Skips if the address already ends with the location (case-insensitive); if
    there is no address, returns the location alone.
    """
    addr = (addr or "").strip().rstrip(",").strip()
    location = (location or "").strip()
    if not location:
        return addr
    if not addr:
        return location
    if addr.lower().rstrip().endswith(location.lower()):
        return addr
    return f"{addr}, {location}"


def _progress_key(term, location: str) -> str:
    return f"{term.category}|{term.subcategory}|{term.term}|{location}"


def run_job(job: JobSpec, on_progress: Optional[Callable[[dict], None]] = None) -> list[dict]:
    """Execute a job and return the collected rows.

    Resumes from an existing output CSV + a `<output>.progress` file of completed
    search keys, so restarts lose nothing. Handles Google blocks with escalating
    cooldowns and a fresh browser, and a 12-consecutive-zero soft-block trip.
    """
    total = job.total_searches()
    progress_path = job.output_path + ".progress"

    rows: list[dict] = []
    seen: set[str] = set()
    completed: set[str] = set()

    # --- Resume: reload prior rows + completed search keys ---
    for r in read_existing_csv(job.output_path):
        rows.append(r)
        seen.add(norm_key(r.get("business_name", ""), r.get("location_searched", "")))
    if Path(progress_path).exists():
        completed = {ln.strip() for ln in Path(progress_path).read_text(encoding="utf-8").splitlines() if ln.strip()}

    def mark_done(key: str) -> None:
        completed.add(key)
        with open(progress_path, "a", encoding="utf-8") as f:
            f.write(key + "\n")

    # --- Dry run: enumerate planned searches, no browser ---
    if job.dry_run:
        done = 0
        for t in job.terms:
            for location in job.locations:
                done += 1
                if on_progress:
                    on_progress({
                        "done": done, "total": total, "term": t.term, "location": location,
                        "added": 0, "total_rows": 0, "planned": True,
                    })
        return []

    from playwright.sync_api import sync_playwright

    state = {"consec_zero": 0, "cool_idx": 0}

    with sync_playwright() as p:
        browser, page = new_browser(p, headless=job.headless)

        def cooldown_restart(reason: str) -> None:
            nonlocal browser, page
            wait = COOLDOWNS[min(state["cool_idx"], len(COOLDOWNS) - 1)]
            state["cool_idx"] += 1
            print(f"!!! BLOCK DETECTED ({reason}) -> waiting {wait // 60} min, then fresh browser", flush=True)
            try:
                browser.close()
            except Exception:
                pass
            time.sleep(wait)
            browser, page = new_browser(p, headless=job.headless)
            state["consec_zero"] = 0

        done = len(completed)
        stop = False
        try:
            Path(job.output_path).parent.mkdir(parents=True, exist_ok=True)
            for t in job.terms:
                if stop:
                    break
                for location in job.locations:
                    key = _progress_key(t, location)
                    if key in completed:
                        continue  # resume: already done
                    query = f"{t.term} {location}"

                    cards = None
                    while cards is None:
                        try:
                            cards = scrape_search(page, query, job.scroll, job.min_delay, job.max_delay)
                        except Blocked:
                            cooldown_restart("CAPTCHA/sorry page")  # retry SAME search
                        except Exception as exc:
                            print(f"  ERROR {query}: {str(exc)[:80]} -> browser restart", flush=True)
                            try:
                                browser.close()
                            except Exception:
                                pass
                            browser, page = new_browser(p, headless=job.headless)
                            cards = []  # crash: skip this search (empty)

                    # Consecutive-zero soft-block trip.
                    if cards:
                        state["consec_zero"] = 0
                        state["cool_idx"] = 0
                    else:
                        state["consec_zero"] += 1
                        if state["consec_zero"] >= CONSEC_ZERO_TRIP:
                            cooldown_restart("12 consecutive zero-result searches")

                    added = 0
                    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
                    for card in cards:
                        parsed = parse_card(card)
                        k = norm_key(parsed["business_name"], location)
                        if k in seen:
                            continue
                        seen.add(k)
                        parsed["address"] = with_location(parsed["address"], location)
                        rows.append({
                            **parsed,
                            "term": t.term,
                            "category": t.category,
                            "subcategory": t.subcategory,
                            "location_searched": location,
                            "emails": "",
                            "socials": "",
                            "source_query": f"maps:{query}",
                            "scraped_at": ts,
                        })
                        added += 1

                    done += 1
                    mark_done(key)
                    write_csv(rows, job.output_path)  # checkpoint after each search
                    if on_progress:
                        on_progress({
                            "done": done, "total": total, "term": t.term, "location": location,
                            "added": added, "total_rows": len(rows), "planned": False,
                        })

                    if job.limit and len(rows) >= job.limit:
                        stop = True
                        break
        finally:
            try:
                browser.close()
            except Exception:
                pass

    # --- Enrichment + final multi-format write ---
    if job.enrich_emails:
        enrich_rows(rows, job.enrich_workers)
    write_outputs(rows, job.output_path, job.formats)
    return rows
