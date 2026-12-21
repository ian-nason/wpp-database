"""Unit tests for the WPP build's parsing and validation gates (no network)."""
import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_database as b  # noqa: E402


def make_row(**over):
    row = {c: "" for c in b.ID_COLS}
    row.update({f: "" for f, _, _ in b.FACTS})
    row.update({"SortOrder": "1", "LocID": "516", "ISO3_code": "NAM", "ISO2_code": "NA",
                "LocTypeID": "4", "LocTypeName": "Country/Area", "ParentID": "903",
                "Location": "Namibia", "VarID": "2", "Variant": "Medium", "Time": "2000"})
    row.update(over)
    return row


def test_header_gate():
    hdr = ",".join(b.ID_COLS + [f for f, _, _ in b.FACTS])
    stream = io.StringIO(hdr + "\n", newline="")
    header, rows = b.parse_rows(stream)
    assert len(header) == 67 and rows == []


def test_header_gate_rejects_changed_layout():
    cols = b.ID_COLS + [f for f, _, _ in b.FACTS]
    cols[13], cols[14] = cols[14], cols[13]
    with pytest.raises(b.BuildError):
        b.parse_rows(io.StringIO(",".join(cols) + "\n", newline=""))


def test_namibia_iso2_na_is_kept_by_csv_parsing():
    hdr = b.ID_COLS + [f for f, _, _ in b.FACTS]
    row = make_row()
    text = ",".join(hdr) + "\n" + ",".join(row[c] for c in hdr) + "\n"
    _, rows = b.parse_rows(io.StringIO(text, newline=""))
    assert rows[0]["ISO2_code"] == "NA"  # the string, not a missing value


def test_empty_cells_map_to_none_not_zero():
    assert b._float("") is None
    assert b._float("0") == 0.0
    assert b._int("") is None


def test_validate_rejects_wrong_counts():
    rows = [make_row()]
    with pytest.raises(b.BuildError):
        b.validate(rows, [])


def test_facts_catalogue_is_consistent():
    names = [f for f, _, _ in b.FACTS]
    assert len(names) == 54 == len(set(names))
    assert all(desc and unit for _, desc, unit in b.FACTS)


def test_compat_view_matches_recovered_catalog():
    # The recovered original catalog: demographics 83,805 rows = 555 x 151
    # (1950-2100, no 2101 boundary rows), 54 indicator definitions, with the
    # 151 Togo corrections applied in place. 68 was its TOTAL column count
    # (13 identity + 54 indicators + derived source_row), not an indicator count.
    assert b.COMPAT_VIEW == "demographics_1950_2100"
    assert b.BASELINE["compat_view_rows"] == 83805 == 555 * 151
    assert len(b.FACTS) == 54
    assert 13 + len(b.FACTS) + 1 == 68
