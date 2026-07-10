"""Deduplication key helper.

Ported from the Arizona scraper's norm_key, but keyed on a free-form location
string instead of a bare city name.
"""
from __future__ import annotations

import re
import unicodedata


def norm_key(name: str, location: str) -> str:
    """Return a normalized dedup key for a (business name, location) pair.

    Lowercases, NFKD-normalizes and drops combining marks (so accented and
    unaccented forms collapse), then strips everything except [a-z0-9|].
    """
    s = f"{name}|{location}".lower()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9|]+", "", s)
