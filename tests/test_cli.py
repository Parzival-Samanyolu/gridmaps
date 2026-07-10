"""CLI-layer parsing tests (regression: 'City, State' must stay one location)."""
import pytest

# cli imports the engine which imports playwright; skip cleanly if absent.
pytest.importorskip("playwright")

from gridmaps.cli import _split_locations, _split_terms, _parse_formats


def test_single_city_state_is_one_location():
    assert _split_locations("Sedona, AZ") == ["Sedona, AZ"]


def test_semicolon_separates_locations():
    assert _split_locations("Sedona, AZ; Phoenix, AZ") == ["Sedona, AZ", "Phoenix, AZ"]


def test_locations_strip_and_drop_empty():
    assert _split_locations(" Mesa, AZ ;; Tucson, AZ ") == ["Mesa, AZ", "Tucson, AZ"]


def test_terms_comma_separated():
    assert _split_terms("dentist, plumber ,electrician") == ["dentist", "plumber", "electrician"]


def test_parse_formats():
    assert _parse_formats("csv,xlsx") == ["csv", "xlsx"]
    assert _parse_formats("ALL") == ["all"]
    assert _parse_formats(None) is None
