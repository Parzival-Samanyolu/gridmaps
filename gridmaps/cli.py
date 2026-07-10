"""Command-line interface: run, quick, validate, presets, version."""
from __future__ import annotations

import argparse
import os
import sys
from typing import Optional

from . import __version__
from .config import build_job, load_config
from .engine import run_job
from .errors import ConfigError, GridMapsError
from .job import JobSpec
from .taxonomies import list_presets

TOS_NOTICE = """\
gridmaps drives a real Chromium browser to read Google Maps result pages.

Automated browser scraping of Google Maps may conflict with Google's Terms of
Service. This is a legal gray area (public business listings). YOU are solely
responsible for how you use this tool and for compliance with all applicable
laws and terms. For production / commercial use, prefer the official Google
Places API (paid), which is the clean, supported path.

To proceed, re-run with --tos-accept (CLI), set `tos_accept: true` in your job
config, or export GRIDMAPS_TOS_ACCEPT=1.
"""


def _parse_formats(value: Optional[str]) -> Optional[list[str]]:
    if value is None:
        return None
    if value.strip().lower() == "all":
        return ["all"]
    return [f.strip().lower() for f in value.split(",") if f.strip()]


def _default_progress(info: dict) -> None:
    tag = "PLAN " if info.get("planned") else ""
    print(
        f"{tag}[{info['done']}/{info['total']}] {info['term']} @ {info['location']}: "
        f"+{info['added']} (total {info['total_rows']})",
        flush=True,
    )


def _env_tos() -> bool:
    return os.environ.get("GRIDMAPS_TOS_ACCEPT", "") == "1"


def _run_job_with_gate(job: JobSpec) -> int:
    effective_accept = job.tos_accepted or _env_tos()
    if not effective_accept and not job.dry_run:
        sys.stderr.write(TOS_NOTICE)
        return 2
    print(f"Job '{job.name}': {len(job.terms)} terms x {len(job.locations)} locations "
          f"= {job.total_searches()} searches -> {job.output_path}", flush=True)
    if job.dry_run:
        print("(dry run: no browser launched)", flush=True)
    rows = run_job(job, on_progress=_default_progress)
    print(f"\nDONE: {len(rows)} businesses -> {job.output_path}", flush=True)
    return 0


def _cmd_run(args) -> int:
    config = load_config(args.config)
    overrides = {
        "output": args.output,
        "formats": _parse_formats(args.format),
        "limit": args.limit,
        "scroll": args.scroll,
        "enrich_emails": True if args.enrich_emails else None,
        "headless": False if args.no_headless else None,
        "dry_run": True if args.dry_run else None,
        "tos_accept": True if args.tos_accept else None,
    }
    job = build_job(config, overrides)
    return _run_job_with_gate(job)


def _split_terms(value: str) -> list[str]:
    """Terms are comma-separated (terms don't contain commas)."""
    return [t.strip() for t in value.split(",") if t.strip()]


def _split_locations(value: str) -> list[str]:
    """Locations are semicolon-separated so 'City, State' commas are preserved."""
    return [loc.strip() for loc in value.split(";") if loc.strip()]


def _cmd_quick(args) -> int:
    config = {
        "name": "quick",
        "terms": _split_terms(args.terms),
        "locations": _split_locations(args.locations),
    }
    overrides = {
        "output": args.output,
        "formats": _parse_formats(args.format),
        "limit": args.limit,
        "scroll": args.scroll,
        "enrich_emails": True if args.enrich_emails else None,
        "min_delay": args.min_delay,
        "max_delay": args.max_delay,
        "dry_run": True if args.dry_run else None,
        "tos_accept": True if args.tos_accept else None,
    }
    job = build_job(config, overrides)
    return _run_job_with_gate(job)


def _cmd_validate(args) -> int:
    config = load_config(args.config)
    job = build_job(config, {})
    print(f"OK: job '{job.name}'")
    print(f"  terms:     {len(job.terms)}")
    print(f"  locations: {len(job.locations)}")
    print(f"  searches:  {job.total_searches()}")
    print(f"  output:    {job.output_path} (formats: {', '.join(job.formats)})")
    return 0


def _cmd_presets(_args) -> int:
    presets = list_presets()
    print("Location presets:")
    for name, count in presets["locations"].items():
        print(f"  {name:24} {count} locations")
    print("Term presets:")
    for name, count in presets["terms"].items():
        print(f"  {name:24} {count} terms")
    return 0


def _cmd_version(_args) -> int:
    print(f"gridmaps {__version__}")
    return 0


def _add_common_overrides(sp, *, quick: bool) -> None:
    sp.add_argument("--output", default=None, help="output CSV path (extension swapped per format)")
    sp.add_argument("--format", default=None, help="comma list of csv,xlsx,json or 'all'")
    sp.add_argument("--limit", type=int, default=None, help="stop after N total rows")
    sp.add_argument("--scroll", type=int, default=None, help="max scroll steps per search")
    sp.add_argument("--enrich-emails", action="store_true", help="scrape emails/socials from websites")
    if quick:
        sp.add_argument("--min-delay", type=float, default=None, help="min per-scroll delay (s)")
        sp.add_argument("--max-delay", type=float, default=None, help="max per-scroll delay (s)")
    sp.add_argument("--tos-accept", action="store_true", help="accept the ToS notice and run")
    sp.add_argument("--dry-run", action="store_true", help="plan searches without launching a browser")


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="gridmaps", description="General-purpose Google Maps business scraper")
    sub = ap.add_subparsers(dest="command")

    run_p = sub.add_parser("run", help="run a saved job config (YAML/JSON) with optional overrides")
    run_p.add_argument("config", help="path to a .yaml/.yml/.json job file")
    _add_common_overrides(run_p, quick=False)
    run_p.add_argument("--no-headless", action="store_true", help="run the browser headed (visible)")
    run_p.set_defaults(func=_cmd_run)

    quick_p = sub.add_parser("quick", help="run a one-off job from --terms and --locations")
    quick_p.add_argument("--terms", required=True, help="comma-separated search terms, e.g. \"dentist,plumber\"")
    quick_p.add_argument("--locations", required=True,
                         help="semicolon-separated 'City, State' strings, e.g. \"Sedona, AZ; Phoenix, AZ\"")
    _add_common_overrides(quick_p, quick=True)
    quick_p.set_defaults(func=_cmd_quick)

    val_p = sub.add_parser("validate", help="validate a job config and print a summary")
    val_p.add_argument("config", help="path to a .yaml/.yml/.json job file")
    val_p.set_defaults(func=_cmd_validate)

    pre_p = sub.add_parser("presets", help="list built-in location and term presets")
    pre_p.set_defaults(func=_cmd_presets)

    ver_p = sub.add_parser("version", help="print the gridmaps version")
    ver_p.set_defaults(func=_cmd_version)

    return ap


def main(argv: Optional[list[str]] = None) -> int:
    ap = build_parser()
    args = ap.parse_args(argv)
    if not getattr(args, "command", None):
        ap.print_help()
        return 1
    try:
        return args.func(args)
    except ConfigError as exc:
        sys.stderr.write(f"config error: {exc}\n")
        return 1
    except GridMapsError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
