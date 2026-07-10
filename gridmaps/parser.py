"""Pure, unit-testable parsing of a Google Maps result card.

No Playwright imports here: the DOM layer (browser.py) turns a card element into
a RawCard (name + raw inner_text + hrefs), and this module extracts structured
fields from that plain data. Everything is best-effort; missing fields become "".
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# US phone: (480) 555-1234, 480-555-1234, +1 480 555 1234
US_PHONE_RE = re.compile(r"(?:\+?1[\s.\-]?)?\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}")
# "4.5(1,234)"
RATING_RE = re.compile(r"(\d\.\d)\s*\(([\d,]+)\)")
# "4.5 stars 1,234 reviews"
RATING_STARS_RE = re.compile(r"(\d\.\d)\s*stars?\s*([\d,]+)\s*review", re.IGNORECASE)
# price: a run of 1-4 '$' not glued to a word char or another '$'
PRICE_RE = re.compile(r"(?<![\w$])(\${1,4})(?![\w$])")


def clean(t: str | None) -> str:
    """Collapse internal whitespace and strip."""
    return re.sub(r"\s+", " ", t).strip() if t else ""


@dataclass
class RawCard:
    """Plain-data view of a Maps card, produced by the DOM layer."""

    name: str
    text: str  # card inner_text WITH newlines preserved
    website_href: str = ""
    place_href: str = ""


def parse_card(raw: RawCard) -> dict:
    """Extract structured fields from a RawCard.

    Returns keys: business_name, address, phone, website, rating, reviews,
    maps_category, price_level, place_url.
    """
    text = raw.text or ""
    name = clean(raw.name)

    m = US_PHONE_RE.search(text)
    phone = clean(m.group(0)) if m else ""
    phone_digits = re.sub(r"\D", "", phone)

    rating, reviews = "", ""
    rm = RATING_RE.search(text)
    if rm:
        rating, reviews = rm.group(1), rm.group(2).replace(",", "")
    else:
        rm2 = RATING_STARS_RE.search(text)
        if rm2:
            rating, reviews = rm2.group(1), rm2.group(2).replace(",", "")

    pm = PRICE_RE.search(text)
    price_level = pm.group(1) if pm else ""

    address, maps_category = "", ""
    for line in text.split("\n"):
        if "·" not in line:  # middle dot separator
            continue
        segs = [clean(s) for s in line.split("·")]
        # maps_category candidate: first segment if it has no digit and no "$"
        first = segs[0] if segs else ""
        cat_candidate = first if (first and not any(ch.isdigit() for ch in first) and "$" not in first) else ""
        # address candidate: a segment with a digit that isn't the phone,
        # isn't a bare price, and doesn't have exactly 10 digits (phone-like).
        addr_candidate = ""
        for s in segs:
            if not s or not any(ch.isdigit() for ch in s):
                continue
            digits = re.sub(r"\D", "", s)
            if phone_digits and digits == phone_digits:
                continue
            if s.replace("$", "").strip() == "":  # bare price
                continue
            if len(digits) == 10:
                continue
            addr_candidate = s
            break
        if addr_candidate:
            address = addr_candidate
            maps_category = cat_candidate
            break

    return {
        "business_name": name,
        "address": address,
        "phone": phone,
        "website": raw.website_href,
        "rating": rating,
        "reviews": reviews,
        "maps_category": maps_category,
        "price_level": price_level,
        "place_url": raw.place_href,
    }
