"""Tests for config resolution, JobSpec construction/validation, and serialization."""
import pytest

from gridmaps.config import build_job, validate
from gridmaps.errors import ConfigError
from gridmaps.job import JobSpec, TermSpec


def test_build_job_with_presets():
    job = build_job({
        "name": "az",
        "terms": {"preset": "arizona.categories"},
        "locations": {"preset": "arizona.tier1"},
    })
    assert job.total_searches() > 0
    assert len(job.terms) > 0
    assert len(job.locations) == 20  # TIER1
    assert all(isinstance(t, TermSpec) for t in job.terms)
    # preset locations are normalized to "City, AZ"
    assert all(loc.endswith(", AZ") for loc in job.locations)


def test_build_job_inline_lists():
    job = build_job({
        "terms": ["dentist", "plumber"],
        "locations": ["Phoenix, AZ", "Tucson, AZ"],
    })
    assert [t.term for t in job.terms] == ["dentist", "plumber"]
    assert job.locations == ["Phoenix, AZ", "Tucson, AZ"]
    assert job.total_searches() == 4


def test_build_job_comma_strings():
    job = build_job({
        "terms": "dentist, plumber",
        "locations": "Phoenix, AZ",
    })
    # comma-split: "Phoenix" and "AZ" become two locations by design of string form
    assert [t.term for t in job.terms] == ["dentist", "plumber"]
    assert job.locations == ["Phoenix", "AZ"]


def test_missing_terms_raises():
    with pytest.raises(ConfigError):
        build_job({"locations": ["Phoenix, AZ"]})


def test_missing_locations_raises():
    with pytest.raises(ConfigError):
        build_job({"terms": ["dentist"]})


def test_invalid_format_raises():
    with pytest.raises(ConfigError):
        build_job({
            "terms": ["dentist"],
            "locations": ["Phoenix, AZ"],
            "output": {"formats": ["pdf"]},
        })


def test_bad_scroll_and_delays_raise():
    with pytest.raises(ConfigError):
        validate(JobSpec(name="x", terms=[TermSpec("a")], locations=["b"], scroll=0))
    with pytest.raises(ConfigError):
        validate(JobSpec(name="x", terms=[TermSpec("a")], locations=["b"], min_delay=0))


def test_overrides_applied():
    job = build_job(
        {"terms": ["dentist"], "locations": ["Phoenix, AZ"]},
        overrides={"limit": 50, "enrich_emails": True, "output": "out/custom.csv",
                   "formats": ["csv", "xlsx"]},
    )
    assert job.limit == 50
    assert job.enrich_emails is True
    assert job.output_path == "out/custom.csv"
    assert job.formats == ["csv", "xlsx"]


def test_jobspec_roundtrip():
    job = build_job({
        "name": "rt",
        "terms": [{"term": "cafe", "category": "Food", "subcategory": "Cafe"}],
        "locations": ["Sedona, AZ"],
        "output": {"formats": ["csv", "json"]},
        "scroll": 30,
        "tos_accept": True,
    })
    clone = JobSpec.from_dict(job.to_dict())
    assert clone.to_dict() == job.to_dict()
    assert clone.terms[0].category == "Food"
    assert clone.tos_accepted is True
