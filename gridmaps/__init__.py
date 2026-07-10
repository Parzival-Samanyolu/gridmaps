"""gridmaps - a general-purpose Google Maps business scraper CLI.

Fork/generalization of an Arizona-specific Maps scraper into a location-agnostic,
job-driven, sellable package. Playwright-based (no paid API); rich field
extraction, optional email/social enrichment, CSV/Excel/JSON export, resume, and
Google block/CAPTCHA recovery.
"""
from __future__ import annotations

__version__ = "0.1.0"

from .engine import run_job
from .job import JobSpec, TermSpec

__all__ = ["run_job", "JobSpec", "TermSpec", "__version__"]
