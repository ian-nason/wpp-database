# UN World Population Prospects 2024 — Demographic Indicators (medium variant)

The United Nations World Population Prospects 2024 **Demographic Indicators**
compact CSV, medium variant, as a single queryable DuckDB database: 555
locations (237 countries/areas plus World, SDG regions, development and income
groups, geographic (sub)regions and ad-hoc groups) × 152 years (1950–2101),
54 indicator columns per location-year, plus the UN's January 2026 interim
correction for Togo as its own table.

| Database table | Rows | Contents |
|---|---:|---|
| `locations` | 555 | One row per WPP location, with `is_aggregate` flag |
| `indicators` | 84,360 | Location × year demographic indicators, exactly as published (estimates 1950–2023, medium projection 2024–2100, plus a 2101 row carrying only `tpopulation1jan`) |
| `togo_interim_update` | 151 | Corrected Togo medium series 1950–2100 (WPP 2024 Interim Update, rev.1, 19 Jan 2026) |
| `indicator_definitions` | 54 | English description + explicit unit for every indicator column |
| `demographics_1950_2100` | 83,805 | **View** (adds no rows): the 1950–2100 universe (555 × 151, no 2101 boundary rows) with the 151 Togo rows taken from `togo_interim_update` |

The published WPP2024 compact CSV includes a `Time = 2101` row whose only
populated indicator is the 1 January 2101 population; it is kept as published,
giving 555 × 152 = 84,360 indicator rows.

## The `demographics_1950_2100` view

The original datapond WPP artifact (before the 2026-12-20 rebuild) carried a
single fact table `demographics` of **83,805 rows** — 555 locations × 151
years (1950–2100), excluding the 555 January-2101 boundary rows — with the
UN's 151 Togo interim-update corrections applied in place, and **68 total
columns** (13 identity columns + the 54 indicator columns + 1 derived
`source_row`). Note: 68 was its *total column count*, not an indicator count;
there are 54 indicator definitions, exactly as here.

The view `demographics_1950_2100` reproduces that row universe over this
database's tables: `indicators` filtered to 1950–2100 with Togo's rows
replaced by `togo_interim_update` (whole-record replacement — corrections are
never counted twice). Its columns are this database's fact layout (`loc_id`,
`time`, `variant` + 54 indicators), not the original's 68-column layout.
Aggregate rows are **as published**: the UN did not revise aggregates after
the Togo correction, so aggregates are not sums of corrected country rows —
in the view exactly as in `indicators`.

Use `indicators` for the raw published edition; use `demographics_1950_2100`
for correction-applied, 2101-free analysis.

## Source edition (pinned)

- Source page: https://population.un.org/wpp/downloads (Standard Projections → CSV format → Demographic Indicators)
- Main file: `WPP2024_Demographic_Indicators_Medium.csv.gz`
  — 16,557,272 bytes, SHA-256 `286ac36bb1415e2e1ade03acfef0a29f0e4c087e2f78e38c48f50c5df89082bc`,
  server Last-Modified `Fri, 13 Dec 2024 19:11:17 GMT`, retrieved 2026-12-20.
- Togo interim update: `WPP2024_CSV_files_update.zip`
  — 943,827 bytes, SHA-256 `eb7846bf5d937ee15060198e1130e770b885e58c24035b314966681ed929ca9f`,
  server Last-Modified `Thu, 22 Jan 2026 17:45:21 GMT`, retrieved 2026-12-20;
  member `WPP2024_Demographic_Indicators_Medium_Update.csv`
  SHA-256 `54e32f583ebe63070ad99978f9cf46882bac00a18220b17a16f2f526f798f4b7`.
- WPP 2024 was released 11 July 2024; the next full revision has been
  postponed to 11 July 2027 (see the WPP 2024 Interim Update release note,
  https://population.un.org/wpp/assets/Files/WPP2024_Release-Note-rev1.pdf).
  WPP2024 is therefore the latest revision as of the retrieval date.

### The Togo correction

The WPP 2024 Interim Update (rev.1, released 19 January 2026) corrects Togo's
population estimates (1950–2023) and medium projections (2024–2100): detailed
2022 census results showed the published WPP 2024 figures double-adjusted for
census undercount (9.1 million vs the official 8.2 million for 2022). Only
Togo changed; **the UN did not revise global or regional aggregates**, and
fertility/mortality *rates* for Togo are unchanged. This database therefore
keeps the main `indicators` table exactly as published (Togo uncorrected) and
ships the corrected series as `togo_interim_update`. Analyses of Togo should
prefer `togo_interim_update`; analyses of aggregates should know the members
no longer sum exactly — that inconsistency is the UN's own publication state,
not an artifact of this build.

## Geography, aggregates, units

- `locations.is_aggregate` is `true` for every location that is not a
  `Country/Area` (World, SDG regions, income/development groups, geographic
  (sub)regions, and the ad-hoc groups such as "ADB region: …", which the
  source ships with an empty `LocTypeName`). Join `indicators.loc_id` to
  `locations.loc_id` and filter `NOT is_aggregate` for country-level work.
- Identifiers kept from the source: UN `LocID` (M49 numeric code for
  countries), ISO3/ISO2 codes, SDMX code, parent location.
- Units are explicit in `indicator_definitions` (and in `DICTIONARY.md`):
  populations, births, deaths and migrants are in **thousands**; rates are
  per 1,000; life expectancies in years; `popgrowthrate` in percent.
- Column names keep the source's stable identifiers (lower-cased by DuckDB:
  `tfr`, `lex`, `imr`, `q5`, …) — `indicator_definitions` translates each.

### Known traps (handled, and to keep handling)

- **Namibia's ISO2 code is the string `NA`.** The build parses with Python's
  `csv` module and never applies default NA-coercion; it hard-fails if any
  Namibia row loses the literal `NA`. If you re-export to CSV and re-read
  with pandas, pass `keep_default_na=False`.
- **Empty cells are NULL, not zero.** The `Time = 2101` rows are NULL in all
  columns except `tpopulation1jan`; `doublingtime` is NULL where growth is
  non-positive; `natchangert`/`cnmr` are NULL for 2101. Nothing is imputed.
- **Aggregates vs members:** always check `is_aggregate`; summing
  `indicators` rows naively double-counts (countries + their many groupings).

## Quick start

```sql
INSTALL httpfs; LOAD httpfs;
ATTACH '<attach_url>' AS wpp (READ_ONLY);
-- World population and TFR trajectory
SELECT time, tpopulation1july, tfr
FROM wpp.indicators i JOIN wpp.locations l USING (loc_id)
WHERE l.location = 'World' AND time IN (1950, 2000, 2024, 2050, 2100);
-- Corrected Togo vs published (raw tables)
SELECT i.time, i.tpopulation1july AS published_k, t.tpopulation1july AS corrected_k
FROM wpp.indicators i
JOIN wpp.locations l USING (loc_id)
JOIN wpp.togo_interim_update t USING (loc_id, time)
WHERE l.iso3_code = 'TGO' AND i.time IN (2000, 2022, 2050);
-- Correction-applied, 1950-2100 only: the compatibility view
-- (Togo rows come from togo_interim_update; everything else as published)
SELECT d.time, d.tpopulation1july AS corrected_k
FROM wpp.demographics_1950_2100 d JOIN wpp.locations l USING (loc_id)
WHERE l.iso3_code = 'TGO' AND d.time IN (2000, 2022, 2050);
```

With the datapond clients: `datapond.connect("wpp")` (Python) /
`datapond_connect("wpp")` (R), then `datapond.describe("wpp")`.

## Build

```bash
uv venv && uv pip install duckdb pyyaml huggingface_hub  # plus datapond-build
python build_database.py --download --workdir data/
python build_database.py --csv-gz data/WPP2024_Demographic_Indicators_Medium.csv.gz \
    --update-zip data/WPP2024_CSV_files_update.zip \
    --out data/wpp.duckdb --validation-out evidence/validation.json
```

The build verifies the pinned SHA-256 of both source files and refuses to
ingest a silently re-posted edition. It hard-fails unless the parse reconciles
to the pinned source edition (84,360 rows, 555 locations, 237 countries, years
1950–2101, 152 Namibia rows with the literal ISO2 code `NA`, 152 Togo rows,
151 interim-update rows, 83,805 rows in the `demographics_1950_2100` view
with exactly 151 Togo rows and the corrected — lower — Togo 2022 population);
see `evidence/validation.json` for the receipt.

## License and attribution

The source data are **Copyright © 2024 by United Nations**, made available
under the Creative Commons license **CC BY 3.0 IGO**
(http://creativecommons.org/licenses/by/3.0/igo/), which permits copying and
redistribution with attribution. License statement recorded from the WPP
downloads page (https://population.un.org/wpp/downloads, served from
`assets/downloads.json`), checked 2026-12-20.

Required attribution / suggested citation:

> United Nations, Department of Economic and Social Affairs, Population
> Division (2024). *World Population Prospects 2024, Online Edition.*

This database is a reorganized redistribution of that dataset (scoped to the
Demographic Indicators compact CSV, medium variant, plus the Togo interim
update); it is not endorsed by the United Nations.
