"""Tests for the pure contact-extraction logic (no network)."""
from gridmaps.enrich import extract_contacts, enrich_rows

SNIPPET = """<html><body>
Contact: <a href="mailto:info@joesdiner.com">email</a> or sales@joesdiner.com
<a href="https://www.facebook.com/joesdiner">FB</a>
<a href="https://instagram.com/joesdiner/">IG</a>
<a href="https://x.com/joes">X</a>
junk image: notanemail@logo.png and tracker@sentry.io
</body></html>"""


def test_extract_emails_and_socials():
    emails, socials = extract_contacts(SNIPPET)
    assert "info@joesdiner.com" in emails
    assert "sales@joesdiner.com" in emails
    assert "facebook.com/joesdiner" in socials
    assert "instagram.com/joesdiner" in socials
    assert "x.com/joes" in socials


def test_extract_filters_junk():
    emails, _ = extract_contacts(SNIPPET)
    assert "logo.png" not in emails      # image filename, not an email
    assert "sentry" not in emails        # tracker junk


def test_extract_empty():
    assert extract_contacts("<html>nothing here</html>") == ("", "")


def test_enrich_rows_skips_rows_without_website():
    rows = [{"website": "", "emails": ""}, {"emails": "already@set.com"}]
    enrich_rows(rows, workers=2)  # no targets -> no network, returns cleanly
    assert rows[0]["emails"] == ""
    assert rows[1]["emails"] == "already@set.com"
