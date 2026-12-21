# UN World Population Prospects 2024 (medium variant) Data Dictionary

Four data tables (locations, indicators, togo_interim_update,
indicator_definitions) and one view.

`demographics_1950_2100` is a VIEW (it adds no rows): the 1950-2100
location-year universe (83,805 rows = 555 x 151; the 555 one-indicator
January-2101 boundary rows excluded) with the 151 Togo rows taken from
`togo_interim_update` (correction applied) instead of `indicators`
(as published). Aggregate rows are as published: the UN did not revise
aggregates after the Togo correction, so they are not sums of corrected
country rows. Use `indicators` for the raw published edition; use this
view for correction-applied, 2101-free analysis. It is not counted in
`_metadata` row totals.

## indicator_definitions

English description and explicit unit for each of the 54 indicator columns of `indicators` and `togo_interim_update`

Rows: 54

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| column_name | VARCHAR | 0.0% | Births |  |
| description | VARCHAR | 0.0% | Births |  |
| unit | VARCHAR | 0.0% | births per 1,000 population |  |

## indicators

WPP 2024 demographic indicators, medium variant, one row per location-year 1950-2101 (estimates 1950-2023, medium projection 2024-2100; the 2101 row carries only tpopulation1jan), exactly as published 2024-12-13 (Togo uncorrected)

Rows: 84,360

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| loc_id | INTEGER | 0.0% | 100 | locations.loc_id |
| time | INTEGER | 0.0% | 1950 |  |
| variant | VARCHAR | 0.0% | Medium |  |
| TPopulation1Jan | DOUBLE | 0.0% | 0.491 |  |
| TPopulation1July | DOUBLE | 0.7% | 0.496 |  |
| TPopulationMale1July | DOUBLE | 0.7% | 0.236 |  |
| TPopulationFemale1July | DOUBLE | 0.7% | 0.258 |  |
| PopDensity | DOUBLE | 0.7% | 0.0487 |  |
| PopSexRatio | DOUBLE | 0.7% | 100.0 |  |
| MedianAgePop | DOUBLE | 0.7% | 12.6167 |  |
| NatChange | DOUBLE | 0.7% | -0.001 |  |
| NatChangeRT | DOUBLE | 0.7% | -0.001 |  |
| PopChange | DOUBLE | 0.7% | -0.001 |  |
| PopGrowthRate | DOUBLE | 0.7% | -0.001 |  |
| DoublingTime | DOUBLE | 41.1% | 1.8295 |  |
| Births | DOUBLE | 0.7% | 0.002 |  |
| Births1519 | DOUBLE | 0.7% | 0.0 |  |
| CBR | DOUBLE | 0.7% | 10.0 |  |
| TFR | DOUBLE | 0.7% | 0.6616 |  |
| NRR | DOUBLE | 0.7% | 0.1631 |  |
| MAC | DOUBLE | 0.7% | 23.693 |  |
| SRB | DOUBLE | 0.7% | 100.0 |  |
| Deaths | DOUBLE | 0.7% | 0.005 |  |
| DeathsMale | DOUBLE | 0.7% | 0.002 |  |
| DeathsFemale | DOUBLE | 0.7% | 0.002 |  |
| CDR | DOUBLE | 0.7% | 0.841 |  |
| LEx | DOUBLE | 0.7% | 10.9891 |  |
| LExMale | DOUBLE | 0.7% | 10.1284 |  |
| LExFemale | DOUBLE | 0.7% | 11.274 |  |
| LE15 | DOUBLE | 0.7% | 10.5504 |  |
| LE15Male | DOUBLE | 0.7% | 10.5303 |  |
| LE15Female | DOUBLE | 0.7% | 12.9325 |  |
| LE65 | DOUBLE | 0.7% | 10.0024 |  |
| LE65Male | DOUBLE | 0.7% | 10.0008 |  |
| LE65Female | DOUBLE | 0.7% | 10.0035 |  |
| LE80 | DOUBLE | 0.7% | 10.0 |  |
| LE80Male | DOUBLE | 0.7% | 1.7505 |  |
| LE80Female | DOUBLE | 0.7% | 10.0001 |  |
| InfantDeaths | DOUBLE | 0.7% | 0.0 |  |
| IMR | DOUBLE | 0.7% | 0.0975 |  |
| LBsurvivingAge1 | DOUBLE | 0.7% | 0.002 |  |
| Under5Deaths | DOUBLE | 0.7% | 0.0 |  |
| Q5 | DOUBLE | 0.7% | 0.1353 |  |
| Q0040 | DOUBLE | 0.7% | 1.5649 |  |
| Q0040Male | DOUBLE | 0.7% | 10.0023 |  |
| Q0040Female | DOUBLE | 0.7% | 0.7396 |  |
| Q0060 | DOUBLE | 0.7% | 10.0706 |  |
| Q0060Male | DOUBLE | 0.7% | 10.2598 |  |
| Q0060Female | DOUBLE | 0.7% | 10.003 |  |
| Q1550 | DOUBLE | 0.7% | 10.0024 |  |
| Q1550Male | DOUBLE | 0.7% | 10.0022 |  |
| Q1550Female | DOUBLE | 0.7% | 1.3908 |  |
| Q1560 | DOUBLE | 0.7% | 10.0095 |  |
| Q1560Male | DOUBLE | 0.7% | 10.063 |  |
| Q1560Female | DOUBLE | 0.7% | 10.0066 |  |
| NetMigrations | DOUBLE | 0.7% | -0.001 |  |
| CNMR | DOUBLE | 0.7% | -0.001 |  |

## locations

The 555 WPP 2024 locations: 237 countries/areas plus World, SDG regions, development/income groups, geographic (sub)regions and ad-hoc groups; is_aggregate = true for everything that is not a country/area

Rows: 555

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| loc_id | INTEGER | 0.0% | 100 | locations.loc_id |
| location | VARCHAR | 0.0% | ADB region: Central and West Asia |  |
| iso3_code | VARCHAR | 57.3% | ABW |  |
| iso2_code | VARCHAR | 57.3% | AD |  |
| sdmx_code | INTEGER | 48.6% | 1 |  |
| loc_type_id | INTEGER | 42.2% | 1 |  |
| loc_type_name | VARCHAR | 42.2% | Ad Hoc groups |  |
| parent_id | INTEGER | 42.2% | 0 |  |
| sort_order | INTEGER | 42.2% | 1 |  |
| notes | VARCHAR | 85.9% | 1 |  |
| is_aggregate | BOOLEAN | 0.0% | false |  |

## togo_interim_update

Corrected Togo medium series 1950-2100 from the WPP 2024 Interim Update (rev.1, 19 Jan 2026) after the 2022 census double-adjustment was found; supersedes Togo rows of `indicators`; aggregates were not revised by the UN

Rows: 151

| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| loc_id | INTEGER | 0.0% | 768 | locations.loc_id |
| time | INTEGER | 0.0% | 1950 |  |
| variant | VARCHAR | 0.0% | Medium |  |
| TPopulation1Jan | DOUBLE | 0.0% | 10082.665 |  |
| TPopulation1July | DOUBLE | 0.0% | 10188.746 |  |
| TPopulationMale1July | DOUBLE | 0.0% | 10002.837 |  |
| TPopulationFemale1July | DOUBLE | 0.0% | 10088.758 |  |
| PopDensity | DOUBLE | 0.0% | 102.402 |  |
| PopSexRatio | DOUBLE | 0.0% | 100.005 |  |
| MedianAgePop | DOUBLE | 0.0% | 15.4 |  |
| NatChange | DOUBLE | 0.0% | 100.043 |  |
| NatChangeRT | DOUBLE | 0.0% | 10.076 |  |
| PopChange | DOUBLE | 0.0% | -199.904 |  |
| PopGrowthRate | DOUBLE | 0.0% | -5.143 |  |
| DoublingTime | DOUBLE | 0.0% | -13.477 |  |
| Births | DOUBLE | 0.0% | 103.776 |  |
| Births1519 | DOUBLE | 0.0% | 10.031 |  |
| CBR | DOUBLE | 0.0% | 15.59 |  |
| TFR | DOUBLE | 0.0% | 2.177107 |  |
| NRR | DOUBLE | 0.0% | 1.042 |  |
| MAC | DOUBLE | 0.0% | 28.05 |  |
| SRB | DOUBLE | 0.0% | 102.6 |  |
| Deaths | DOUBLE | 0.0% | 101.737 |  |
| DeathsMale | DOUBLE | 0.0% | 101.714 |  |
| DeathsFemale | DOUBLE | 0.0% | 100.273 |  |
| CDR | DOUBLE | 0.0% | 10.032 |  |
| LEx | DOUBLE | 0.0% | 41.926 |  |
| LExMale | DOUBLE | 0.0% | 40.416 |  |
| LExFemale | DOUBLE | 0.0% | 43.495 |  |
| LE15 | DOUBLE | 0.0% | 45.577 |  |
| LE15Male | DOUBLE | 0.0% | 44.495 |  |
| LE15Female | DOUBLE | 0.0% | 46.684 |  |
| LE65 | DOUBLE | 0.0% | 10.293 |  |
| LE65Male | DOUBLE | 0.0% | 10.013 |  |
| LE65Female | DOUBLE | 0.0% | 10.632 |  |
| LE80 | DOUBLE | 0.0% | 3.943 |  |
| LE80Male | DOUBLE | 0.0% | 3.844 |  |
| LE80Female | DOUBLE | 0.0% | 4.042 |  |
| InfantDeaths | DOUBLE | 0.0% | 10.009 |  |
| IMR | DOUBLE | 0.0% | 100.843 |  |
| LBsurvivingAge1 | DOUBLE | 0.0% | 101.917 |  |
| Under5Deaths | DOUBLE | 0.0% | 10.006 |  |
| Q5 | DOUBLE | 0.0% | 100.414 |  |
| Q0040 | DOUBLE | 0.0% | 101.285 |  |
| Q0040Male | DOUBLE | 0.0% | 100.702 |  |
| Q0040Female | DOUBLE | 0.0% | 101.442 |  |
| Q0060 | DOUBLE | 0.0% | 139.169 |  |
| Q0060Male | DOUBLE | 0.0% | 165.145 |  |
| Q0060Female | DOUBLE | 0.0% | 112.484 |  |
| Q1550 | DOUBLE | 0.0% | 100.484 |  |
| Q1550Male | DOUBLE | 0.0% | 100.402 |  |
| Q1550Female | DOUBLE | 0.0% | 100.543 |  |
| Q1560 | DOUBLE | 0.0% | 119.506 |  |
| Q1560Male | DOUBLE | 0.0% | 142.597 |  |
| Q1560Female | DOUBLE | 0.0% | 100.289 |  |
| NetMigrations | DOUBLE | 0.0% | -0.029 |  |
| CNMR | DOUBLE | 0.0% | -0.008 |  |

## demographics_1950_2100


| Column | Type | Nulls | Example | Join |
|--------|------|-------|---------|------|
| loc_id | INTEGER | 0.0% | 100 | locations.loc_id |
| time | INTEGER | 0.0% | 1950 |  |
| variant | VARCHAR | 0.0% | Medium |  |
| TPopulation1Jan | DOUBLE | 0.0% | 0.491 |  |
| TPopulation1July | DOUBLE | 0.0% | 0.496 |  |
| TPopulationMale1July | DOUBLE | 0.0% | 0.236 |  |
| TPopulationFemale1July | DOUBLE | 0.0% | 0.258 |  |
| PopDensity | DOUBLE | 0.0% | 0.0487 |  |
| PopSexRatio | DOUBLE | 0.0% | 100.0 |  |
| MedianAgePop | DOUBLE | 0.0% | 12.6167 |  |
| NatChange | DOUBLE | 0.0% | -0.001 |  |
| NatChangeRT | DOUBLE | 0.0% | -0.001 |  |
| PopChange | DOUBLE | 0.0% | -0.001 |  |
| PopGrowthRate | DOUBLE | 0.0% | -0.001 |  |
| DoublingTime | DOUBLE | 40.7% | -13.477 |  |
| Births | DOUBLE | 0.0% | 0.002 |  |
| Births1519 | DOUBLE | 0.0% | 0.0 |  |
| CBR | DOUBLE | 0.0% | 10.0 |  |
| TFR | DOUBLE | 0.0% | 0.6616 |  |
| NRR | DOUBLE | 0.0% | 0.1631 |  |
| MAC | DOUBLE | 0.0% | 23.693 |  |
| SRB | DOUBLE | 0.0% | 100.0 |  |
| Deaths | DOUBLE | 0.0% | 0.005 |  |
| DeathsMale | DOUBLE | 0.0% | 0.002 |  |
| DeathsFemale | DOUBLE | 0.0% | 0.002 |  |
| CDR | DOUBLE | 0.0% | 0.841 |  |
| LEx | DOUBLE | 0.0% | 10.9891 |  |
| LExMale | DOUBLE | 0.0% | 10.1284 |  |
| LExFemale | DOUBLE | 0.0% | 11.274 |  |
| LE15 | DOUBLE | 0.0% | 10.5504 |  |
| LE15Male | DOUBLE | 0.0% | 10.5303 |  |
| LE15Female | DOUBLE | 0.0% | 12.9325 |  |
| LE65 | DOUBLE | 0.0% | 10.0024 |  |
| LE65Male | DOUBLE | 0.0% | 10.0008 |  |
| LE65Female | DOUBLE | 0.0% | 10.0035 |  |
| LE80 | DOUBLE | 0.0% | 10.0 |  |
| LE80Male | DOUBLE | 0.0% | 1.7505 |  |
| LE80Female | DOUBLE | 0.0% | 10.0001 |  |
| InfantDeaths | DOUBLE | 0.0% | 0.0 |  |
| IMR | DOUBLE | 0.0% | 0.0975 |  |
| LBsurvivingAge1 | DOUBLE | 0.0% | 0.002 |  |
| Under5Deaths | DOUBLE | 0.0% | 0.0 |  |
| Q5 | DOUBLE | 0.0% | 0.1353 |  |
| Q0040 | DOUBLE | 0.0% | 1.5649 |  |
| Q0040Male | DOUBLE | 0.0% | 10.0023 |  |
| Q0040Female | DOUBLE | 0.0% | 0.7396 |  |
| Q0060 | DOUBLE | 0.0% | 10.0706 |  |
| Q0060Male | DOUBLE | 0.0% | 10.2598 |  |
| Q0060Female | DOUBLE | 0.0% | 10.003 |  |
| Q1550 | DOUBLE | 0.0% | 10.0024 |  |
| Q1550Male | DOUBLE | 0.0% | 10.0022 |  |
| Q1550Female | DOUBLE | 0.0% | 1.3908 |  |
| Q1560 | DOUBLE | 0.0% | 10.0095 |  |
| Q1560Male | DOUBLE | 0.0% | 10.063 |  |
| Q1560Female | DOUBLE | 0.0% | 10.0066 |  |
| NetMigrations | DOUBLE | 0.0% | -0.001 |  |
| CNMR | DOUBLE | 0.0% | -0.001 |  |
