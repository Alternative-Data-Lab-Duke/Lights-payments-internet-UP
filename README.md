# Lights, Payments and Internet: Uttar Pradesh district pilot

Duke Alternative Data Lab, pilot for the joint paper with EkStep's Data DHARA team.

**Question.** Which districts in Uttar Pradesh are economically busy but slow to take digital payments, and is internet quality part of the reason?

**Second question (for the paper).** What does it take to link free alternative datasets at district level, and where in the Data DHARA seven-stage lifecycle does the work get stuck?

## Main output

`up_district_panel_final.xlsx` (also `.csv`): one row per district per quarter, 75 districts, Jan-Mar 2019 to Jan-Mar 2026, 2,175 rows, 24 columns. The `column_guide` sheet explains every column; the `about` sheet lists coverage and cautions.

`stall_log.csv`: every problem we hit while building and using the data, with the lifecycle stage, the workaround, time spent and whether the cause was technical or institutional.

## Data sources

| Data | Source | License |
|---|---|---|
| UPI payments, users, shops | PhonePe Pulse, September 2026 release (commit 257bf38) | CDLA-Permissive-2.0 |
| Night-time lights | NASA Black Marble VNP46A2, via Google Earth Engine | NASA open data, citation requested |
| Internet speed | Ookla Speedtest open data (AWS) | CC BY-NC-SA 4.0 |
| Population, town/village map | EU JRC GHSL (GHS_POP, GHS_SMOD), via Google Earth Engine | Free reuse with attribution |
| Census 2011 | Census of India, Primary Census Abstract | Government of India |
| District boundaries and LGD codes | ramSeraph/indian_admin_boundaries | CC0 |
| Village mobile coverage (Dec 2020) | Lok Sabha Unstarred Question 4589, 30 March 2022 | Parliament record |

**License note.** Files that contain Ookla data (`ookla_*.csv`, `rural_urban_internet_by_district.csv`, the combined tables and the final panel) inherit CC BY-NC-SA 4.0: non-commercial use only, share alike, with attribution to Ookla.

## How to reproduce (run in this order)

Python 3 with `pandas geopandas pyarrow duckdb openpyxl rasterio`. Earth Engine scripts are in `gee/`.

1. `make_up_shapefile.py`: downloads district boundaries, makes `up_districts_lgd.zip` for Earth Engine.
2. `build_pulse_up.py`: PhonePe Pulse for UP districts, pinned to the Sep 2026 release.
3. `build_lookup.py`: matches PhonePe district names to official LGD codes (`up_district_lookup.csv`).
4. `ookla_up_districts.py`: average internet speed per district per quarter, 2019 Q1 to 2026 Q1.
5. `gee/01_night_lights_by_district.js` in Earth Engine, then `check_ntl.py`.
6. `combine.py`: joins lights, PhonePe and internet on LGD code.
7. `gee/02_population_by_district.js` (2020/2025 and 2010/2015), then `per_person.py`.
8. Download the Census 2011 district file, then `census_check.py` (GHSL vs census).
9. `per_person_anchored.py`: population corrected to the census (`up_combined_district_quarter_v3.csv`).
10. `equally_busy.py`, `more_controls.py`: does internet matter once busyness, literacy and urban share are accounted for?
11. `gee/03_town_village_map.js`, then `ookla_rural_urban.py` and `rural_test.py`: village vs town internet.
12. `trends.py`: change from 2021 to 2026.
13. `make_final_table.py`: the final panel and column guide.

## What we found (early results)

- PhonePe shops in UP grew from about 1 to 33 per 1,000 residents between early 2019 and early 2026.
- Districts with faster internet have more PhonePe shops and payments, but once urban share (and busyness and literacy) is accounted for, internet speed shows no link with shops. Being urban explains most of the difference between districts.
- Official figures show almost every UP village had mobile coverage in Dec 2020; free data does not show network reliability.
- The gap between districts is widening. Kaushambi fell from 49th to 75th of 75 for PhonePe shops per 1,000 residents between 2021 and 2026.

## Cautions

- PhonePe covers one app only (about 47% of UPI payments in April 2026). Shop and user counts are running totals.
- Population is a modelled estimate, corrected to Census 2011.
- Correlation is not causation. These are district totals, so towns and villages inside a district cannot be separated.
- 33 of 75 LGD codes are not yet checked against an official source.
