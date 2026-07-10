"""Playwright DOM layer: launch a browser, drive a Maps search, extract cards.

This is the fragile, hard-won part of the tool. The reliability behaviors here
(consent-wall reject + re-goto, /sorry/ + CAPTCHA detection, scroll-to-end feed,
ad-link filtering) are ported from the original Arizona scraper and must be
preserved behaviorally.
"""
from __future__ import annotations

import random
from typing import Optional

from .errors import Blocked
from .parser import RawCard, clean

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
]

FEED = "div[role='feed']"
CARD_SEL = "div[role='feed'] > div > div[jsaction]"
BLOCK_MARKERS = ("unusual traffic", "detected unusual", "are not a robot", "recaptcha", "/sorry/")


def new_browser(p, headless: bool = True):
    """Launch chromium and return (browser, page) with a random UA + en-US locale."""
    browser = p.chromium.launch(headless=headless, args=["--no-sandbox", "--disable-dev-shm-usage"])
    page = browser.new_page(user_agent=random.choice(USER_AGENTS), locale="en-US")
    return browser, page


def search_url(query: str) -> str:
    """Build a Maps search URL for a query string (English UI)."""
    q = query.replace(" ", "+").replace(",", "%2C")
    return f"https://www.google.com/maps/search/{q}/?hl=en"


def extract_card(handle) -> Optional[RawCard]:
    """Turn a card element handle into a RawCard, or None if it has no name."""
    name_el = handle.query_selector("div.fontHeadlineSmall, a.hfpxzc")
    if not name_el:
        return None
    name = clean(name_el.get_attribute("aria-label") or name_el.inner_text())
    if not name:
        return None

    place_href = ""
    link_el = handle.query_selector("a.hfpxzc")
    if link_el:
        place_href = link_el.get_attribute("href") or ""

    website = ""
    wlink = handle.query_selector("a[data-value='Website'], a[aria-label*='Visit']")
    if wlink:
        href = wlink.get_attribute("href") or ""
        if href.startswith("http") and "/aclk" not in href and "googleadservices" not in href:
            website = href

    return RawCard(name=name, text=handle.inner_text(), website_href=website, place_href=place_href)


def scrape_search(page, query, max_scroll, min_delay=2.0, max_delay=3.0) -> list[RawCard]:
    """Run one Maps search and return its cards. Raises Blocked on a Google block.

    Behavior ported from the Arizona scraper:
    - goto (domcontentloaded, 45s), then handle the consent wall (reject/accept +
      re-goto so the feed actually loads; the cookie then persists for the session),
    - raise Blocked immediately on a /sorry/ redirect,
    - scroll the feed until the card count is stable 3x or "end of the list" text,
    - if zero cards, sniff the body for block markers and raise Blocked.
    """
    url = search_url(query)
    page.goto(url, timeout=45000, wait_until="domcontentloaded")
    page.wait_for_timeout(2500)

    # Consent wall (common on datacenter IPs). Reject/accept then re-goto: the feed
    # does not load on the consent redirect, but the cookie now persists per session.
    if "consent.google" in page.url:
        for sel in ["button[aria-label='Reject all']", "button[aria-label='Accept all']"]:
            el = page.query_selector(sel)
            if el:
                try:
                    el.click()
                    page.wait_for_timeout(2000)
                except Exception:
                    pass
                break
        page.goto(url, timeout=45000, wait_until="domcontentloaded")
        page.wait_for_timeout(3500)

    if "/sorry/" in page.url or "google.com/sorry" in page.url:
        raise Blocked(query)

    prev, stable = 0, 0
    for _ in range(max_scroll):
        try:
            page.eval_on_selector(FEED, "el => el.scrollBy(0, el.scrollHeight)")
        except Exception:
            break
        page.wait_for_timeout(int(random.uniform(min_delay, max_delay) * 1000))
        now = len(page.query_selector_all(CARD_SEL))
        body = page.inner_text("body") if now else ""
        if "You've reached the end of the list" in body or "end of the list" in body:
            break
        if now == prev:
            stable += 1
            if stable >= 3:
                break
        else:
            stable, prev = 0, now

    out: list[RawCard] = []
    for handle in page.query_selector_all(CARD_SEL):
        card = extract_card(handle)
        if card is not None:
            out.append(card)

    if not out:
        low = (page.inner_text("body") or "").lower()
        if any(s in low for s in BLOCK_MARKERS):
            raise Blocked(query)
    return out
