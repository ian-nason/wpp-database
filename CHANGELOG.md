# Changelog

## 2026-12-21 — compatibility view + corrected reconciliation (wpp-2)

- The original artifact's catalog was recovered: its single fact table
  `demographics` had **83,805 rows** (555 × 151, years 1950–2100, the 555
  January-2101 boundary rows excluded) with the 151 Togo interim-update
  corrections applied in place, and **68 TOTAL columns** = 13 identity
  columns + 54 indicator columns + 1 derived `source_row`. The 2026-12-20
  changelog entry's "68 fact columns, which the published layout cannot
  reproduce" is thereby corrected: 68 was the total column count, not an
  indicator count; there were always 54 indicator definitions, as here.
- Added the view `demographics_1950_2100` (83,805 rows, adds no data):
  `indicators` restricted to 1950–2100 with Togo's rows replaced by
  `togo_interim_update` (whole-record replacement; corrections never counted
  twice; aggregates as published — the UN did not revise them).
- All four data tables are unchanged from the previous revision (verified by
  set-difference: 0 differing rows).
- No data rewrite; this revision adds the view and corrects documentation.

## 2026-12-20 — fresh rebuild (wpp-rebuild-1)

- Fresh from-source implementation; the prior private artifact is
  unrecoverable and no byte reproduction is claimed.
- Source edition: WPP2024 Demographic Indicators compact CSV, medium variant
  (posted 2024-12-13), plus the WPP 2024 Interim Update (rev.1, 19 Jan 2026)
  carrying the corrected Togo series; both pinned by SHA-256.
- Tables: `locations` (555), `indicators` (84,360 = 555 × 152, years
  1950–2101), `togo_interim_update` (151), `indicator_definitions` (54),
  plus `_metadata`/`_columns`.
- Reconciliation to the lost artifact's recorded figures: 555 locations match
  exactly; rows 84,360 vs 83,805 because the published file includes the
  Time=2101 one-indicator row (555 × 151 = 83,805 without it); the compact
  CSV carries 54 indicator columns (67 total incl. 13 identity columns) vs a
  recorded "68 fact columns", which the published layout cannot reproduce.
- Namibia's ISO2 string code `NA` preserved; empty cells are NULL; the
  published Togo series kept as-is with the correction in its own table.
