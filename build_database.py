#!/usr/bin/env python3
"""Build the UN World Population Prospects 2024 demographic-indicators database
(medium variant, compact CSV) as a native DuckDB file.

Source edition (pinned)
-----------------------
* ``WPP2024_Demographic_Indicators_Medium.csv.gz`` -- the UN Population
  Division's World Population Prospects 2024 "Demographic Indicators" compact
  CSV, medium variant (estimates 1950-2023 + medium projection 2024-2100,
  plus a Time=2101 row that carries only the 1 January 2101 population).
  Posted 2024-12-13, retrieved 2026-12-20.
* ``WPP2024_CSV_files_update.zip`` member
  ``WPP2024_Demographic_Indicators_Medium_Update.csv`` -- the WPP 2024
  *Interim Update* (rev.1, released 19 January 2026) that corrects Togo's
  population estimates and medium projections after the 2022 census
  clarification. Only Togo changes; aggregates were NOT revised by the UN.
  The corrected Togo series is loaded as its own table
  (``togo_interim_update``); the main ``indicators`` table is the main file
  exactly as published.

This is a FRESH implementation of the same source family as the original
datapond WPP artifact (whose bytes are not reproduced). The original's
recovered catalog records a single 83,805-row, 68-column fact table
``demographics``: 555 locations x 151 years (1950-2100, the 555 January-2101
boundary rows excluded), with the UN's 151 Togo interim-update corrections
applied in place, and 68 TOTAL columns (13 identity columns + 54 indicator
columns + 1 derived ``source_row``) -- NOT 68 indicators; there are 54
indicator definitions, same as here. This rebuild keeps the published file's
full row universe (555 x 152 = 84,360, including the 2101 boundary rows, Togo
uncorrected, corrections in ``togo_interim_update``) and exposes the
original's correction-applied 1950-2100 row universe as the view
``demographics_1950_2100`` (83,805 rows).

Parsing rules (deliberate):
* The CSV is parsed with Python's ``csv`` module, never with default-NA
  readers: Namibia's ISO2 code is the literal string ``"NA"`` and must
  survive. The build hard-fails if any Namibia row lacks ISO2 ``"NA"``.
* Empty source cells become SQL NULL. Nothing else is coerced to NULL and no
  value is imputed.
* Aggregates (World, SDG regions, income groups, development groups,
  subregions, ad-hoc groups such as "ADB region: ..." which the source ships
  with an empty LocTypeName) are distinguishable from countries/areas through
  ``locations.is_aggregate`` (true unless LocTypeName = 'Country/Area').

Usage:
    python build_database.py --download --workdir data/
    python build_database.py --csv-gz data/WPP2024_Demographic_Indicators_Medium.csv.gz \
        --update-zip data/WPP2024_CSV_files_update.zip --out data/wpp.duckdb
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

SOURCE_PAGE = "https://population.un.org/wpp/downloads"
LICENSE_URL = "http://creativecommons.org/licenses/by/3.0/igo/"
ATTRIBUTION = (
    "United Nations, Department of Economic and Social Affairs, Population "
    "Division (2024). World Population Prospects 2024, Online Edition. "
    "Copyright (c) 2024 by United Nations, made available under a Creative "
    "Commons license CC BY 3.0 IGO: http://creativecommons.org/licenses/by/3.0/igo/"
)

MAIN_URL = ("https://population.un.org/wpp/assets/Excel%20Files/"
            "1_Indicator%20(Standard)/CSV_FILES/WPP2024_Demographic_Indicators_Medium.csv.gz")
MAIN_SHA256 = "286ac36bb1415e2e1ade03acfef0a29f0e4c087e2f78e38c48f50c5df89082bc"
MAIN_BYTES = 16557272

UPDATE_URL = ("https://population.un.org/wpp/assets/Excel%20Files/"
              "1_Indicator%20(Standard)/WPP2024_CSV_files_update.zip")
UPDATE_SHA256 = "eb7846bf5d937ee15060198e1130e770b885e58c24035b314966681ed929ca9f"
UPDATE_BYTES = 943827
UPDATE_MEMBER = "WPP2024_Demographic_Indicators_Medium_Update.csv"
UPDATE_MEMBER_SHA256 = "54e32f583ebe63070ad99978f9cf46882bac00a18220b17a16f2f526f798f4b7"

ID_COLS = ["SortOrder", "LocID", "Notes", "ISO3_code", "ISO2_code", "SDMX_code",
           "LocTypeID", "LocTypeName", "ParentID", "Location", "VarID", "Variant", "Time"]

# The 54 fact columns of the compact demographic-indicators CSV, in file order,
# with English descriptions and explicit units (WPP publication conventions).
FACTS: list[tuple[str, str, str]] = [
    ("TPopulation1Jan", "Total population on 1 January", "thousands"),
    ("TPopulation1July", "Total population on 1 July", "thousands"),
    ("TPopulationMale1July", "Male population on 1 July", "thousands"),
    ("TPopulationFemale1July", "Female population on 1 July", "thousands"),
    ("PopDensity", "Population density (1 July)", "persons per square km"),
    ("PopSexRatio", "Population sex ratio (1 July)", "males per 100 females"),
    ("MedianAgePop", "Median age of population (1 July)", "years"),
    ("NatChange", "Natural change: births minus deaths", "thousands"),
    ("NatChangeRT", "Rate of natural change", "per 1,000 population"),
    ("PopChange", "Population change", "thousands"),
    ("PopGrowthRate", "Population growth rate", "percent"),
    ("DoublingTime", "Population annual doubling time", "years"),
    ("Births", "Births", "thousands"),
    ("Births1519", "Births by women aged 15 to 19", "thousands"),
    ("CBR", "Crude birth rate", "births per 1,000 population"),
    ("TFR", "Total fertility rate", "live births per woman"),
    ("NRR", "Net reproduction rate", "surviving daughters per woman"),
    ("MAC", "Mean age of childbearing", "years"),
    ("SRB", "Sex ratio at birth", "males per 100 female births"),
    ("Deaths", "Total deaths", "thousands"),
    ("DeathsMale", "Male deaths", "thousands"),
    ("DeathsFemale", "Female deaths", "thousands"),
    ("CDR", "Crude death rate", "deaths per 1,000 population"),
    ("LEx", "Life expectancy at birth, both sexes", "years"),
    ("LExMale", "Male life expectancy at birth", "years"),
    ("LExFemale", "Female life expectancy at birth", "years"),
    ("LE15", "Life expectancy at age 15, both sexes", "years"),
    ("LE15Male", "Male life expectancy at age 15", "years"),
    ("LE15Female", "Female life expectancy at age 15", "years"),
    ("LE65", "Life expectancy at age 65, both sexes", "years"),
    ("LE65Male", "Male life expectancy at age 65", "years"),
    ("LE65Female", "Female life expectancy at age 65", "years"),
    ("LE80", "Life expectancy at age 80, both sexes", "years"),
    ("LE80Male", "Male life expectancy at age 80", "years"),
    ("LE80Female", "Female life expectancy at age 80", "years"),
    ("InfantDeaths", "Infant deaths, under age 1", "thousands"),
    ("IMR", "Infant mortality rate", "infant deaths per 1,000 live births"),
    ("LBsurvivingAge1", "Live births surviving to age 1", "thousands"),
    ("Under5Deaths", "Deaths under age 5", "thousands"),
    ("Q5", "Under-five mortality rate", "deaths under age 5 per 1,000 live births"),
    ("Q0040", "Mortality before age 40, both sexes", "deaths under age 40 per 1,000 live births"),
    ("Q0040Male", "Male mortality before age 40", "deaths under age 40 per 1,000 male live births"),
    ("Q0040Female", "Female mortality before age 40", "deaths under age 40 per 1,000 female live births"),
    ("Q0060", "Mortality before age 60, both sexes", "deaths under age 60 per 1,000 live births"),
    ("Q0060Male", "Male mortality before age 60", "deaths under age 60 per 1,000 male live births"),
    ("Q0060Female", "Female mortality before age 60", "deaths under age 60 per 1,000 female live births"),
    ("Q1550", "Mortality between age 15 and 50, both sexes", "deaths per 1,000 alive at age 15"),
    ("Q1550Male", "Male mortality between age 15 and 50", "deaths per 1,000 males alive at age 15"),
    ("Q1550Female", "Female mortality between age 15 and 50", "deaths per 1,000 females alive at age 15"),
    ("Q1560", "Mortality between age 15 and 60, both sexes", "deaths per 1,000 alive at age 15"),
    ("Q1560Male", "Male mortality between age 15 and 60", "deaths per 1,000 males alive at age 15"),
    ("Q1560Female", "Female mortality between age 15 and 60", "deaths per 1,000 females alive at age 15"),
    ("NetMigrations", "Net number of migrants", "thousands"),
    ("CNMR", "Net migration rate", "per 1,000 population"),
]

BASELINE = {
    "rows": 84360,
    "locations": 555,
    "countries": 237,
    "years": 152,          # 1950..2101
    "year_min": 1950,
    "year_max": 2101,
    "namibia_rows": 152,   # every one must carry ISO2_code == "NA"
    "togo_rows": 152,
    "update_rows": 151,    # Togo interim update, 1950..2100
    "columns": 67,
    "compat_view_rows": 83805,  # 555 x 151 (1950-2100): the original artifact's row universe
}

COMPAT_VIEW = "demographics_1950_2100"


class BuildError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest: Path, expect_sha256: str, expect_bytes: int) -> None:
    print(f"downloading {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "datapond-build/0.1.5"})
    with urllib.request.urlopen(req, timeout=300) as resp, open(dest, "wb") as out:
        n = 0
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            n += len(chunk)
            if n > (1 << 30):
                raise BuildError("download exceeded the 1 GiB cap")
            out.write(chunk)
    got = sha256_file(dest)
    if dest.stat().st_size != expect_bytes or got != expect_sha256:
        raise BuildError(
            f"{dest.name}: got {dest.stat().st_size} B sha256 {got}; "
            f"expected {expect_bytes} B sha256 {expect_sha256}. The UN has "
            "re-posted a different edition; re-pin the source before building.")


def parse_rows(text_stream) -> tuple[list[str], list[dict]]:
    reader = csv.reader(text_stream)
    header = next(reader)
    if len(header) != BASELINE["columns"]:
        raise BuildError(f"expected {BASELINE['columns']} columns, found {len(header)}")
    if header[:13] != ID_COLS or [f for f, _, _ in FACTS] != header[13:]:
        raise BuildError("column layout changed; refusing to guess")
    rows = []
    for raw in reader:
        if len(raw) != len(header):
            raise BuildError(f"ragged row: {raw[:3]}...")
        rows.append(dict(zip(header, raw)))
    return header, rows


def _int(v: str):
    return int(v) if v != "" else None


def _float(v: str):
    return float(v) if v != "" else None


def validate(rows: list[dict], update_rows: list[dict]) -> dict:
    obs = {
        "rows": len(rows),
        "locations": len({r["LocID"] for r in rows}),
        "countries": len({r["LocID"] for r in rows if r["LocTypeName"] == "Country/Area"}),
        "years": len({r["Time"] for r in rows}),
        "year_min": min(int(r["Time"]) for r in rows),
        "year_max": max(int(r["Time"]) for r in rows),
        "namibia_rows": sum(1 for r in rows if r["ISO3_code"] == "NAM" and r["ISO2_code"] == "NA"),
        "togo_rows": sum(1 for r in rows if r["ISO3_code"] == "TGO"),
        "update_rows": len(update_rows),
        "columns": BASELINE["columns"],
        # The compatibility view's universe: every 1950-2100 row, once
        # (Togo rows are replaced, not added, so the count is unchanged).
        "compat_view_rows": sum(1 for r in rows if int(r["Time"]) <= 2100),
    }
    mism = {k: (BASELINE[k], obs[k]) for k in BASELINE if obs[k] != BASELINE[k]}
    if mism:
        raise BuildError(f"baseline reconciliation failed: {mism}")
    # Namibia trap: every NAM row must carry the literal ISO2 'NA'.
    bad_nam = [r for r in rows if r["ISO3_code"] == "NAM" and r["ISO2_code"] != "NA"]
    if bad_nam:
        raise BuildError("Namibia rows lost their ISO2 'NA' code")
    # The Time=2101 rows carry only TPopulation1Jan.
    for r in rows:
        if r["Time"] == "2101":
            extra = [f for f, _, _ in FACTS[1:] if r[f] != ""]
            if extra:
                raise BuildError(f"Time=2101 row unexpectedly carries {extra[:3]}")
    if {r["ISO3_code"] for r in update_rows} != {"TGO"}:
        raise BuildError("interim update contains locations other than Togo")
    return obs


def build_db(rows: list[dict], update_rows: list[dict], out: Path) -> dict:
    import duckdb
    from datapond_build.metadata import (build_columns_table, ensure_metadata,
                                         export_dictionary, user_tables)

    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    con = duckdb.connect(str(out))
    con.execute("SET memory_limit='2GB'")
    con.execute("SET threads=2")

    con.execute("""
        CREATE TABLE locations (
            loc_id INTEGER PRIMARY KEY,
            location VARCHAR NOT NULL,
            iso3_code VARCHAR,
            iso2_code VARCHAR,
            sdmx_code INTEGER,
            loc_type_id INTEGER,
            loc_type_name VARCHAR,
            parent_id INTEGER,
            sort_order INTEGER,
            notes VARCHAR,
            is_aggregate BOOLEAN NOT NULL
        )""")
    fact_ddl = ", ".join(f"{name} DOUBLE" for name, _, _ in FACTS)
    for tbl in ("indicators", "togo_interim_update"):
        con.execute(f"""
            CREATE TABLE {tbl} (
                loc_id INTEGER,
                time INTEGER,
                variant VARCHAR,
                {fact_ddl},
                PRIMARY KEY (loc_id, time)
            )""")
    con.execute("""
        CREATE TABLE indicator_definitions (
            column_name VARCHAR PRIMARY KEY,
            description VARCHAR NOT NULL,
            unit VARCHAR NOT NULL
        )""")

    seen = {}
    for r in rows:
        lid = int(r["LocID"])
        if lid not in seen:
            seen[lid] = (
                lid, r["Location"],
                r["ISO3_code"] or None, r["ISO2_code"] or None, _int(r["SDMX_code"]),
                _int(r["LocTypeID"]), r["LocTypeName"] or None, _int(r["ParentID"]),
                _int(r["SortOrder"]), r["Notes"] or None,
                r["LocTypeName"] != "Country/Area",
            )
    con.executemany(
        "INSERT INTO locations VALUES (?,?,?,?,?,?,?,?,?,?,?)", list(seen.values()))

    def insert_facts(tbl: str, rws: list[dict]) -> None:
        placeholders = ",".join("?" for _ in range(3 + len(FACTS)))
        params = [
            [int(r["LocID"]), int(r["Time"]), r["Variant"]] +
            [_float(r[f]) for f, _, _ in FACTS]
            for r in rws
        ]
        con.executemany(f"INSERT INTO {tbl} VALUES ({placeholders})", params)

    insert_facts("indicators", rows)
    insert_facts("togo_interim_update", update_rows)
    con.executemany("INSERT INTO indicator_definitions VALUES (?,?,?)", FACTS)

    # Database-level Namibia trap check (after load): the literal string must be there.
    na = con.execute("SELECT count(*) FROM locations WHERE iso3_code='NAM' AND iso2_code='NA'").fetchone()[0]
    if na != 1:
        raise BuildError("Namibia's ISO2 'NA' did not survive the load")

    # Compatibility view: the original artifact's row universe -- 1950-2100
    # (the 555 January-2101 boundary rows excluded), with the 151 Togo rows
    # taken from the interim update (whole-record replacement, exactly as the
    # original applied them). Aggregates stay as published: the UN did not
    # revise them, so they are NOT sums of corrected country rows. The view
    # adds no rows and is not counted in _metadata.
    togo_locid = con.execute(
        "SELECT loc_id FROM locations WHERE iso3_code='TGO'").fetchone()[0]
    con.execute(f"""
        CREATE VIEW {COMPAT_VIEW} AS
        SELECT * FROM indicators
        WHERE time BETWEEN 1950 AND 2100 AND loc_id <> {togo_locid}
        UNION ALL
        SELECT * FROM togo_interim_update""")
    compat_rows, compat_togo = con.execute(
        f"SELECT count(*), count(*) FILTER (loc_id = {togo_locid}) FROM {COMPAT_VIEW}").fetchone()
    if compat_rows != BASELINE["compat_view_rows"] or compat_togo != 151:
        raise BuildError(f"compatibility view reconciliation failed: {compat_rows} rows, {compat_togo} Togo rows")
    corrected_2022 = con.execute(
        f"SELECT tpopulation1july FROM {COMPAT_VIEW} WHERE loc_id = {togo_locid} AND time = 2022").fetchone()[0]
    published_2022 = con.execute(
        f"SELECT tpopulation1july FROM indicators WHERE loc_id = {togo_locid} AND time = 2022").fetchone()[0]
    if not (corrected_2022 < 8500 < published_2022):
        raise BuildError(
            f"Togo 2022 correction semantics broken: view {corrected_2022}, published {published_2022}")

    descriptions = {
        "locations": ("The 555 WPP 2024 locations: 237 countries/areas plus World, SDG regions, "
                      "development/income groups, geographic (sub)regions and ad-hoc groups; "
                      "is_aggregate = true for everything that is not a country/area"),
        "indicators": ("WPP 2024 demographic indicators, medium variant, one row per location-year "
                       "1950-2101 (estimates 1950-2023, medium projection 2024-2100; the 2101 row "
                       "carries only tpopulation1jan), exactly as published 2024-12-13 (Togo uncorrected)"),
        "togo_interim_update": ("Corrected Togo medium series 1950-2100 from the WPP 2024 Interim Update "
                                "(rev.1, 19 Jan 2026) after the 2022 census double-adjustment was found; "
                                "supersedes Togo rows of `indicators`; aggregates were not revised by the UN"),
        "indicator_definitions": ("English description and explicit unit for each of the 54 indicator "
                                  "columns of `indicators` and `togo_interim_update`"),
    }
    join_hints = {"loc_id": "locations.loc_id"}
    # _metadata covers the four data tables only (the view adds no rows and
    # must not inflate row totals); the view is documented in _columns and in
    # the dictionary.
    tables = user_tables(con)
    ensure_metadata(con, descriptions=descriptions, tables=tables,
                    source_url=SOURCE_PAGE,
                    license="CC BY 3.0 IGO (United Nations)",
                    replace=True)
    tables_and_view = tables + [COMPAT_VIEW]
    build_columns_table(con, join_hints=join_hints, tables=tables_and_view, quiet=True)
    export_dictionary(con, Path(__file__).resolve().parent / "DICTIONARY.md",
                      title="UN World Population Prospects 2024 (medium variant) Data Dictionary",
                      intro=[
                          "Four data tables (locations, indicators, togo_interim_update,",
                          "indicator_definitions) and one view.",
                          "",
                          f"`{COMPAT_VIEW}` is a VIEW (it adds no rows): the 1950-2100",
                          "location-year universe (83,805 rows = 555 x 151; the 555 one-indicator",
                          "January-2101 boundary rows excluded) with the 151 Togo rows taken from",
                          "`togo_interim_update` (correction applied) instead of `indicators`",
                          "(as published). Aggregate rows are as published: the UN did not revise",
                          "aggregates after the Togo correction, so they are not sums of corrected",
                          "country rows. Use `indicators` for the raw published edition; use this",
                          "view for correction-applied, 2101-free analysis. It is not counted in",
                          "`_metadata` row totals.",
                      ],
                      tables=tables_and_view, style="registry")
    counts = {t: con.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0] for t in tables_and_view}
    con.execute("CHECKPOINT")
    con.close()
    return counts


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv-gz", type=Path, help="path to WPP2024_Demographic_Indicators_Medium.csv.gz")
    ap.add_argument("--update-zip", type=Path, help="path to WPP2024_CSV_files_update.zip")
    ap.add_argument("--download", action="store_true", help="fetch the pinned sources into --workdir")
    ap.add_argument("--workdir", type=Path, default=Path("data"))
    ap.add_argument("--out", type=Path, default=Path("data/wpp.duckdb"))
    ap.add_argument("--validation-out", type=Path, default=None)
    args = ap.parse_args(argv)

    csv_gz = args.csv_gz
    update_zip = args.update_zip
    if args.download:
        args.workdir.mkdir(parents=True, exist_ok=True)
        csv_gz = args.workdir / "WPP2024_Demographic_Indicators_Medium.csv.gz"
        update_zip = args.workdir / "WPP2024_CSV_files_update.zip"
        fetch(MAIN_URL, csv_gz, MAIN_SHA256, MAIN_BYTES)
        fetch(UPDATE_URL, update_zip, UPDATE_SHA256, UPDATE_BYTES)
    if not csv_gz or not update_zip:
        ap.error("--csv-gz and --update-zip are required unless --download is given")

    for path, sha, size in ((csv_gz, MAIN_SHA256, MAIN_BYTES), (update_zip, UPDATE_SHA256, UPDATE_BYTES)):
        got = sha256_file(path)
        if path.stat().st_size != size or got != sha:
            raise BuildError(f"{path.name}: size/sha256 mismatch (got {got}); re-pin the source")

    with gzip.open(csv_gz, "rt", encoding="utf-8-sig", newline="") as f:
        _, rows = parse_rows(f)
    with zipfile.ZipFile(update_zip) as z:
        member = z.read(UPDATE_MEMBER)
    if hashlib.sha256(member).hexdigest() != UPDATE_MEMBER_SHA256:
        raise BuildError(f"{UPDATE_MEMBER}: sha256 mismatch inside the update zip")
    _, update_rows = parse_rows(io.StringIO(member.decode("utf-8-sig"), newline=""))

    obs = validate(rows, update_rows)
    counts = build_db(rows, update_rows, args.out)
    receipt = {
        "baseline": BASELINE,
        "observed": obs,
        "table_rows": counts,
        "sources": {
            "main": {"url": MAIN_URL, "sha256": MAIN_SHA256, "bytes": MAIN_BYTES},
            "update": {"url": UPDATE_URL, "sha256": UPDATE_SHA256, "bytes": UPDATE_BYTES,
                       "member": UPDATE_MEMBER, "member_sha256": UPDATE_MEMBER_SHA256},
        },
        "reconciled": True,
    }
    if args.validation_out:
        args.validation_out.parent.mkdir(parents=True, exist_ok=True)
        args.validation_out.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"table_rows": counts, "reconciled": True}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
