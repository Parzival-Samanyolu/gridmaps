"""Taxonomy registry: reusable location and search-term presets.

Presets let a user run large, curated jobs without spelling out hundreds of
cities/terms. Location presets are plain lists of "City, State" strings; term
presets are lists of TermSpec (term + category + subcategory tags).
"""
from __future__ import annotations

from ..errors import ConfigError
from ..job import TermSpec
from . import arizona

LOCATION_PRESETS: dict[str, list[str]] = {
    "arizona.tier1": [f"{c}, AZ" for c in arizona.TIER1],
    "arizona.tier2": [f"{c}, AZ" for c in arizona.TIER2],
    "arizona.all": [f"{c}, AZ" for c in arizona.ALL_CITIES],
}

TERM_PRESETS: dict[str, list[dict]] = {
    "arizona.categories": [
        {"term": term, "category": cat, "subcategory": label}
        for cat, subs in arizona.SUBCATEGORIES.items()
        for (label, term) in subs
    ],
}


def location_preset(name: str) -> list[str]:
    """Return the list of location strings for a named preset."""
    if name not in LOCATION_PRESETS:
        raise ConfigError(
            f"Unknown location preset '{name}'. Known: {', '.join(sorted(LOCATION_PRESETS))}"
        )
    return list(LOCATION_PRESETS[name])


def term_preset(name: str) -> list[TermSpec]:
    """Return the list of TermSpec for a named preset."""
    if name not in TERM_PRESETS:
        raise ConfigError(
            f"Unknown term preset '{name}'. Known: {', '.join(sorted(TERM_PRESETS))}"
        )
    return [TermSpec.from_dict(d) for d in TERM_PRESETS[name]]


def list_presets() -> dict:
    """Return preset names + item counts (for the `presets` CLI command)."""
    return {
        "locations": {name: len(items) for name, items in sorted(LOCATION_PRESETS.items())},
        "terms": {name: len(items) for name, items in sorted(TERM_PRESETS.items())},
    }
