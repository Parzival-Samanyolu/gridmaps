"""Tests for the output writers and the resume reader."""
import csv

import pytest

from gridmaps.output import (
    CSV_COLUMNS,
    read_existing_csv,
    write_csv,
    write_json,
    write_outputs,
)

SAMPLE = [
    {"business_name": "Joe's Diner", "address": "123 Main St, Sedona, AZ",
     "location_searched": "Sedona, AZ", "phone": "(480) 555-1234",
     "rating": "4.5", "reviews": "1234", "term": "diner"},
    {"business_name": "Sedona Cafe", "address": "9 Oak Creek, Sedona, AZ",
     "location_searched": "Sedona, AZ", "phone": "", "term": "cafe"},
]


def test_csv_roundtrip(tmp_path):
    path = str(tmp_path / "out.csv")
    write_csv(SAMPLE, path)
    back = read_existing_csv(path)
    assert len(back) == 2
    assert back[0]["business_name"] == "Joe's Diner"
    assert back[0]["rating"] == "4.5"
    # header uses the fixed column order
    with open(path, encoding="utf-8-sig") as f:
        header = next(csv.reader(f))
    assert header == CSV_COLUMNS


def test_csv_ignores_extra_keys(tmp_path):
    path = str(tmp_path / "extra.csv")
    write_csv([{"business_name": "X", "not_a_column": "boom"}], path)
    back = read_existing_csv(path)
    assert back[0]["business_name"] == "X"
    assert "not_a_column" not in back[0]


def test_read_missing_returns_empty(tmp_path):
    assert read_existing_csv(str(tmp_path / "nope.csv")) == []


def test_write_json(tmp_path):
    import json
    path = str(tmp_path / "out.json")
    write_json(SAMPLE, path)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    assert data[0]["business_name"] == "Joe's Diner"


def test_write_outputs_all_formats(tmp_path):
    pytest.importorskip("openpyxl")
    base = str(tmp_path / "results" / "run.csv")
    written = write_outputs(SAMPLE, base, ["all"])
    exts = sorted(p.rsplit(".", 1)[-1] for p in written)
    assert exts == ["csv", "json", "xlsx"]
    for p in written:
        assert __import__("os").path.exists(p)


def test_write_outputs_dedups_formats(tmp_path):
    base = str(tmp_path / "run.csv")
    written = write_outputs(SAMPLE, base, ["csv", "csv"])
    assert len(written) == 1


def test_write_xlsx(tmp_path):
    pytest.importorskip("openpyxl")
    from openpyxl import load_workbook
    from gridmaps.output import write_xlsx
    path = str(tmp_path / "out.xlsx")
    write_xlsx(SAMPLE, path)
    wb = load_workbook(path)
    ws = wb.active
    assert [c.value for c in ws[1]] == CSV_COLUMNS
    assert ws.max_row == 3  # header + 2 rows
