"""Output writers and resume reader (CSV / JSON / Excel)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

CSV_COLUMNS = [
    "term", "category", "subcategory", "business_name", "address", "location_searched",
    "phone", "website", "rating", "reviews", "maps_category", "price_level", "place_url",
    "emails", "socials", "source_query", "scraped_at",
]


def _ensure_parent(path: str) -> None:
    parent = Path(path).parent
    if str(parent):
        parent.mkdir(parents=True, exist_ok=True)


def write_csv(rows: list[dict], path: str) -> None:
    """Write rows to a UTF-8-BOM CSV with the fixed column order."""
    _ensure_parent(path)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def write_json(rows: list[dict], path: str) -> None:
    _ensure_parent(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)


def write_xlsx(rows: list[dict], path: str) -> None:
    from openpyxl import Workbook

    _ensure_parent(path)
    wb = Workbook()
    ws = wb.active
    ws.append(CSV_COLUMNS)
    for r in rows:
        ws.append([r.get(col, "") for col in CSV_COLUMNS])
    wb.save(path)


def _swap_ext(base_path: str, ext: str) -> str:
    return str(Path(base_path).with_suffix(ext))


def write_outputs(rows: list[dict], base_path: str, formats: list[str]) -> list[str]:
    """Write each requested format, swapping the extension of base_path.

    "all" expands to csv, xlsx, json. Returns the list of paths written.
    """
    fmts: list[str] = []
    for f in formats:
        if f == "all":
            fmts.extend(["csv", "xlsx", "json"])
        else:
            fmts.append(f)
    seen: set[str] = set()
    written: list[str] = []
    for fmt in fmts:
        if fmt in seen:
            continue
        seen.add(fmt)
        if fmt == "csv":
            p = _swap_ext(base_path, ".csv")
            write_csv(rows, p)
        elif fmt == "json":
            p = _swap_ext(base_path, ".json")
            write_json(rows, p)
        elif fmt == "xlsx":
            p = _swap_ext(base_path, ".xlsx")
            write_xlsx(rows, p)
        else:
            continue
        written.append(p)
    return written


def read_existing_csv(path: str) -> list[dict]:
    """Read a previously written CSV back into a list of dict rows (for resume)."""
    p = Path(path)
    if not p.exists():
        return []
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))
