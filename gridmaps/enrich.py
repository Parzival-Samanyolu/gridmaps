"""Optional email/social enrichment: fetch a business website and scrape contacts.

Best-effort and network-tolerant: every fetch error is swallowed to ("", "").
Pure stdlib (urllib) so it has no heavy deps.
"""
from __future__ import annotations

import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, Optional

_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
       "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
_MAX_BYTES = 500 * 1024

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

# junk we never want to treat as a contact email
_EMAIL_JUNK = ("sentry", "example.com", "email.png", "@2x", "wixpress")
_EMAIL_JUNK_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")

_SOCIAL_HOSTS = {
    "facebook": ("facebook.com",),
    "instagram": ("instagram.com",),
    "linkedin": ("linkedin.com",),
    "twitter": ("twitter.com", "x.com"),
    "youtube": ("youtube.com", "youtu.be"),
    "tiktok": ("tiktok.com",),
}
_URL_RE = re.compile(r"https?://[^\s\"'<>()]+", re.IGNORECASE)


def _keep_email(e: str) -> bool:
    low = e.lower()
    if any(low.endswith(ext) for ext in _EMAIL_JUNK_EXT):
        return False
    if any(j in low for j in _EMAIL_JUNK):
        return False
    return True


def extract_contacts(html: str) -> tuple[str, str]:
    """Pure extraction: (emails, socials) as comma-joined strings from HTML text.

    Sees only the given HTML (server-rendered); JS-injected contacts are missed.
    """
    emails: list[str] = []
    seen_e: set[str] = set()
    for e in EMAIL_RE.findall(html):
        low = e.lower()
        if low in seen_e or not _keep_email(e):
            continue
        seen_e.add(low)
        emails.append(e)

    socials: list[str] = []
    seen_s: set[str] = set()
    for u in _URL_RE.findall(html):
        low = u.lower()
        for hosts in _SOCIAL_HOSTS.values():
            if any(h in low for h in hosts):
                clean = u.rstrip(".,);\"'")
                if clean not in seen_s:
                    seen_s.add(clean)
                    socials.append(clean)
                break

    return ", ".join(emails), ", ".join(socials)


def enrich_website(url: str, timeout: int = 12) -> tuple[str, str]:
    """Fetch a website and return (emails, socials) as comma-joined strings.

    Any network/parse error returns ("", "").
    """
    if not url:
        return "", ""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _UA})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(_MAX_BYTES)
        html = raw.decode("utf-8", errors="replace")
    except Exception:
        return "", ""
    return extract_contacts(html)


def enrich_rows(rows: list[dict], workers: int, on_progress: Optional[Callable[[int, int], None]] = None) -> None:
    """Fill emails/socials in-place for rows with a website and no emails yet."""
    targets = [r for r in rows if r.get("website") and not r.get("emails")]
    total = len(targets)
    if not total:
        if on_progress:
            on_progress(0, 0)
        return
    done = 0
    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        futures = {ex.submit(enrich_website, r["website"]): r for r in targets}
        for fut in as_completed(futures):
            r = futures[fut]
            try:
                emails, socials = fut.result()
            except Exception:
                emails, socials = "", ""
            r["emails"] = emails
            r["socials"] = socials
            done += 1
            if on_progress:
                on_progress(done, total)
