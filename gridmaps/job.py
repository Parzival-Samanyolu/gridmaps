"""Job model: the serializable description of a scrape run.

A job is the cross product of `terms` x `locations`. Each search is one Google
Maps query `"{term} {location}"`. Keeping JobSpec serializable makes it the
future API request body / worker payload for a SaaS deployment.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TermSpec:
    """A single search term, optionally tagged with a taxonomy category."""

    term: str
    category: str = ""
    subcategory: str = ""

    def to_dict(self) -> dict:
        return {"term": self.term, "category": self.category, "subcategory": self.subcategory}

    @classmethod
    def from_dict(cls, d: dict) -> "TermSpec":
        return cls(
            term=d.get("term", ""),
            category=d.get("category", ""),
            subcategory=d.get("subcategory", ""),
        )


@dataclass
class JobSpec:
    """A complete, serializable scrape job."""

    name: str
    terms: list[TermSpec]
    locations: list[str]
    output_path: str = "results/gridmaps.csv"
    formats: list[str] = field(default_factory=lambda: ["csv"])
    scroll: int = 25
    limit: Optional[int] = None
    enrich_emails: bool = False
    enrich_workers: int = 20
    min_delay: float = 2.0
    max_delay: float = 3.0
    headless: bool = True
    dry_run: bool = False
    tos_accepted: bool = False

    def total_searches(self) -> int:
        return len(self.terms) * len(self.locations)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "terms": [t.to_dict() for t in self.terms],
            "locations": list(self.locations),
            "output_path": self.output_path,
            "formats": list(self.formats),
            "scroll": self.scroll,
            "limit": self.limit,
            "enrich_emails": self.enrich_emails,
            "enrich_workers": self.enrich_workers,
            "min_delay": self.min_delay,
            "max_delay": self.max_delay,
            "headless": self.headless,
            "dry_run": self.dry_run,
            "tos_accepted": self.tos_accepted,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "JobSpec":
        terms = [TermSpec.from_dict(t) if isinstance(t, dict) else TermSpec(term=str(t)) for t in d.get("terms", [])]
        kwargs = {k: v for k, v in d.items() if k != "terms"}
        kwargs["terms"] = terms
        kwargs.setdefault("locations", [])
        return cls(**kwargs)
