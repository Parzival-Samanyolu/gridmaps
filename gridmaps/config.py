"""Config loading, resolution, and JobSpec construction/validation.

A config is a plain dict (from YAML/JSON or the CLI). build_job() maps it onto a
JobSpec, resolving preset references for terms/locations, applies CLI overrides,
and validates the result.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from .errors import ConfigError
from .job import JobSpec, TermSpec
from .taxonomies import location_preset, term_preset

_VALID_FORMATS = {"csv", "xlsx", "json", "all"}


def load_config(path: str) -> dict:
    """Load a YAML (.yaml/.yml) or JSON (.json) config file into a dict."""
    p = Path(path)
    ext = p.suffix.lower()
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"Cannot read config file '{path}': {exc}") from exc

    if ext in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError as exc:
            raise ConfigError("PyYAML is required to read YAML configs (pip install PyYAML)") from exc
        data = yaml.safe_load(text)
    elif ext == ".json":
        data = json.loads(text)
    else:
        raise ConfigError(f"Unknown config extension '{ext}' (use .yaml, .yml or .json)")

    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise ConfigError("Config root must be a mapping/object")
    return data


def _resolve_locations(spec) -> list[str]:
    if spec is None:
        return []
    if isinstance(spec, dict):
        name = spec.get("preset")
        if name:
            return location_preset(name)
        return []
    if isinstance(spec, str):
        return [s.strip() for s in spec.split(",") if s.strip()]
    if isinstance(spec, (list, tuple)):
        return [str(s).strip() for s in spec if str(s).strip()]
    raise ConfigError(f"Cannot interpret locations spec: {spec!r}")


def _resolve_terms(spec) -> list[TermSpec]:
    if spec is None:
        return []
    if isinstance(spec, dict):
        name = spec.get("preset")
        if name:
            return term_preset(name)
        # a single inline term dict
        if "term" in spec:
            return [TermSpec.from_dict(spec)]
        return []
    if isinstance(spec, str):
        return [TermSpec(term=s.strip()) for s in spec.split(",") if s.strip()]
    if isinstance(spec, (list, tuple)):
        out: list[TermSpec] = []
        for item in spec:
            if isinstance(item, dict):
                out.append(TermSpec.from_dict(item))
            elif str(item).strip():
                out.append(TermSpec(term=str(item).strip()))
        return out
    raise ConfigError(f"Cannot interpret terms spec: {spec!r}")


def build_job(config: Optional[dict], overrides: Optional[dict] = None) -> JobSpec:
    """Build a validated JobSpec from a config dict plus optional CLI overrides."""
    config = config or {}
    overrides = overrides or {}

    output = config.get("output") or {}
    if isinstance(output, str):
        output = {"path": output}
    enrich = config.get("enrich") or {}
    rate = config.get("rate") or {}

    job = JobSpec(
        name=config.get("name", "gridmaps-job"),
        terms=_resolve_terms(config.get("terms")),
        locations=_resolve_locations(config.get("locations")),
        output_path=output.get("path", "results/gridmaps.csv"),
        formats=list(output.get("formats") or ["csv"]),
        scroll=int(config.get("scroll", 25)),
        limit=config.get("limit"),
        enrich_emails=bool(enrich.get("emails", False)),
        enrich_workers=int(enrich.get("workers", 20)),
        min_delay=float(rate.get("min_delay", 2.0)),
        max_delay=float(rate.get("max_delay", 3.0)),
        headless=bool(config.get("headless", True)),
        dry_run=bool(config.get("dry_run", False)),
        tos_accepted=bool(config.get("tos_accept", False)),
    )

    # Apply CLI overrides -- only keys actually present.
    o = overrides
    if "terms" in o and o["terms"] is not None:
        job.terms = _resolve_terms(o["terms"])
    if "locations" in o and o["locations"] is not None:
        job.locations = _resolve_locations(o["locations"])
    if o.get("output") is not None:
        job.output_path = o["output"]
    if o.get("formats") is not None:
        job.formats = list(o["formats"])
    if o.get("scroll") is not None:
        job.scroll = int(o["scroll"])
    if o.get("limit") is not None:
        job.limit = int(o["limit"])
    if o.get("enrich_emails") is not None:
        job.enrich_emails = bool(o["enrich_emails"])
    if o.get("min_delay") is not None:
        job.min_delay = float(o["min_delay"])
    if o.get("max_delay") is not None:
        job.max_delay = float(o["max_delay"])
    if o.get("headless") is not None:
        job.headless = bool(o["headless"])
    if o.get("dry_run") is not None:
        job.dry_run = bool(o["dry_run"])
    if o.get("tos_accept") is not None:
        job.tos_accepted = bool(o["tos_accept"])

    validate(job)
    return job


def validate(job: JobSpec) -> None:
    """Raise ConfigError if the job is not runnable."""
    if not job.terms:
        raise ConfigError("Job has no terms (add terms or a term preset)")
    if not job.locations:
        raise ConfigError("Job has no locations (add locations or a location preset)")
    bad = set(job.formats) - _VALID_FORMATS
    if bad:
        raise ConfigError(f"Invalid formats {sorted(bad)}; allowed: {sorted(_VALID_FORMATS)}")
    if job.scroll <= 0:
        raise ConfigError("scroll must be > 0")
    if job.min_delay <= 0 or job.max_delay <= 0:
        raise ConfigError("min_delay and max_delay must be > 0")
