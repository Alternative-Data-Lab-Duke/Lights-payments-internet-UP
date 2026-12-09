# Lights, Payments and Internet in Uttar Pradesh

A pilot project by the **Duke Alternative Data Lab**, done for a joint paper with **EkStep Foundation's Data DHARA team**.

## What is this?

We wanted to know which districts in Uttar Pradesh (UP) are **busy and doing well, but where shops are slow to accept digital payments** like PhonePe. We also wanted to know whether **poor internet** is part of the reason.

No single dataset can answer that. So we took **four kinds of free, public data** and lined them up, district by district, for all 75 districts of UP:

| What we wanted to know | What we used |
|---|---|
| How busy is a district? | **Satellite photos of lights at night** (from NASA). Busier places glow brighter. |
| How many shops take digital payments? | **PhonePe's public data** on payments, users and shops in each district. |
| How good is the internet? | **Internet speed tests** people run on the Speedtest app (from Ookla). |
| How many people live there? | **A population map** (from the European Commission), checked against India's 2011 census. |

We also kept a **diary of every problem we hit** while doing this. That diary is the evidence for our second question: **why is it so hard to use this kind of data together?**

## What we found

**1. Digital payments have grown hugely.** In early 2019, UP had about **1 shop on PhonePe for every 1,000 people**. By early 2026 it was about **33**.

**2. Towns, not internet, explain the differences.** Districts with more towns have more shops on PhonePe *and* faster internet. When we compared districts that are equally urban, **internet speed made no difference**. Villages have slower internet than towns, but still more than enough for a phone payment. Government figures also show almost every village in UP has mobile signal.

**3. The gap is getting wider.** Districts that were ahead in 2021 have pulled further ahead since.

**4. Some districts are falling behind fast.** **Kaushambi** went from the middle of the list (49th of 75) in 2021 to **last (75th)** in 2026. Kanpur Dehat, Unnao and Rampur also slipped a lot. The free data can't tell us why. These districts are worth checking on the ground.

**5. We caught our own mistakes along the way.** Our first way of counting made Noida, UP's richest district, look like it was behind. We fixed the measure. The population map also overcounted some districts, so we corrected it against the census. Without these checks we would have named the wrong districts.

## Why was this so hard?

Each dataset is fine on its own. **The trouble starts when you try to put them together.** We wrote down **28 problems**:

- **17 we could fix ourselves** with some computer work. For example, PhonePe's data comes as 102 separate small files, and it spells district names its own way.
- **11 only the organisations that own the data can fix.** For example:
  - PhonePe doesn't use the government's official district codes.
  - There's no free official map of district borders.
  - India has no up-to-date population figure for each district (the last census was 2011).
  - PhonePe only gives one total per district, so you can't see payments to shops, or compare towns with villages.
  - Nobody publishes how reliable mobile signal is in each district.

Anyone else who tries this has to redo all the same fixes. EkStep calls this wasted effort the **"workaround tax"**.

EkStep's Data DHARA framework describes **seven stages** data must pass through before it is useful to people and AI. In short: found, described, made to match other data, listed in a catalogue, protected, easy to access, and ready for AI. Most of our problems were at two stages:
- **"Made to match other data"** (datasets don't share the same district names or codes). These took the most work to fix.
- **"Easy to access"** (the detail you need isn't published at all). These we couldn't fix.

## What's in this folder

| File | What it is |
|---|---|
| **`up_district_panel_final.xlsx`** | **The main result.** One row for each district for each 3-month period, from early 2019 to early 2026. Open the `column_guide` sheet to see what every column means. |
| **`stall_log.csv`** | **The diary of problems.** What went wrong, which stage, how we got around it, and whether we could fix it ourselves. |
| `up_district_lookup.csv` | PhonePe's district names matched to the government's official district codes. |
| `*.py` files | The steps we ran, in Python. See "For technical readers" below. |
| `gee/` folder | The steps we ran in Google Earth Engine (satellite and population maps). |
| Other `.csv` files | Tables created along the way. |

## Words we use

| Word | Meaning |
|---|---|
| **LGD code** | The official number the government gives every district (from the Local Government Directory). |
| **PhonePe Pulse** | PhonePe's free public data on digital payments. |
| **Night lights** | How bright an area looks from space at night. Used as a sign of how busy it is. |
| **Ookla** | The company behind the Speedtest app. It shares speed-test results for free. |
| **GHSL** | A free population map made by the European Commission. |
| **Quarter** | A 3-month period: Jan to Mar, Apr to Jun, Jul to Sep, Oct to Dec. |
| **Data DHARA** | EkStep's work on making public data usable by people and AI. |

## Please keep in mind

- **PhonePe is one app.** It handles about half of UPI payments. Google Pay, Paytm and others are not included.
- **Shop counts include every shop ever signed up**, even ones no longer active.
- **Population figures are estimates**, corrected to the 2011 census.
- **Things happening together is not proof that one causes the other.**
- **33 of the 75 district codes** still need checking against an official source.
- **Internet data comes with a condition:** files that include Ookla data may only be used for **non-commercial** purposes, and must be shared on the same terms.

## What's next

1. Put our tables through **EkStep's Data DHARA Toolkit** (their software for making data usable) and see which of our 28 problems it solves.
2. Test whether an **AI assistant connected to the Toolkit** answers questions about UP districts correctly, compared with an ordinary chatbot.
3. Write our part of the **joint paper** with EkStep.

---

## For technical readers

### Data sources and licenses

| Data | Source | License |
|---|---|---|
| UPI payments, users, shops | PhonePe Pulse, September 2026 release (commit 257bf38) | CDLA-Permissive-2.0 |
| Night-time lights | NASA Black Marble VNP46A2, via Google Earth Engine | NASA open data, citation requested |
| Internet speed | Ookla Speedtest open data (AWS) | CC BY-NC-SA 4.0 |
| Population, town/village map | EU JRC GHSL (GHS_POP, GHS_SMOD), via Google Earth Engine | Free reuse with attribution |
| Census 2011 | Census of India, Primary Census Abstract (`2011-IndiaStateDist-0000.xlsx`, Population Finder) | Government of India |
| District boundaries and LGD codes | ramSeraph/indian_admin_boundaries | CC0 |
| Village mobile coverage (Dec 2020) | Lok Sabha Unstarred Question 4589, 30 March 2022 | Parliament record |

Files containing Ookla data (`ookla_*.csv`, `rural_urban_internet_by_district.csv`, the combined tables and the final table) inherit CC BY-NC-SA 4.0.

### How to reproduce (run in this order)

Python 3 with `pandas geopandas pyarrow duckdb openpyxl rasterio`. In the `gee/` scripts, change `YOUR_PROJECT` to your Earth Engine project.

1. `make_up_shapefile.py`: district boundaries; upload `up_districts_lgd.zip` to Earth Engine as a table asset.
2. `build_pulse_up.py`: PhonePe Pulse for UP districts.
3. `build_lookup.py`: PhonePe names to LGD codes.
4. `ookla_up_districts.py`: internet speed per district per quarter.
5. `gee/01_night_lights_by_district.js`, then `check_ntl.py`.
6. `combine.py`: joins lights, PhonePe and internet.
7. `gee/02_population_by_district.js` (2020/2025, then 2010/2015), then `per_person.py`.
8. Download the Census 2011 district file, then `census_check.py`.
9. `per_person_anchored.py`: population corrected to the census.
10. `equally_busy.py`, `more_controls.py`: internet tests.
11. `gee/03_town_village_map.js`, then `ookla_rural_urban.py`, `rural_test.py`: village vs town internet.
12. `trends.py`: change from 2021 to 2026.
13. `make_final_table.py`: final table and column guide.

### Methods in brief

- **Lights:** NASA quality flag 0 or 1 only; average per pixel over the quarter, then over the district.
- **Internet:** each speed-test tile goes to the district holding its centre; averages weighted by number of tests.
- **Population:** GHSL 2020 and 2025, straight line in between, scaled per district group by census 2011 / GHSL 2011. Amethi, Hapur, Shamli and Sambhal (created after 2011) are grouped with their parent districts for the census check. Check results: UP total +3.8%, rank agreement 0.993, median gap 3.7%, 7 of 69 groups off by more than 10%.
- **Links between measures:** rank (Spearman) correlations across the 75 districts. "Taking a factor into account" means removing what that factor explains from both measures and measuring what link is left. Internet tests use the average of Apr 2025 to Mar 2026. Mobile speed vs shops per 1,000 residents: 0.64 with no adjustment, 0.52 after brightness, 0.03 after brightness, literacy and urban share.
- **Town vs village:** GHSL settlement classes 21 to 30 = town, 11 to 13 = village. 94% to 97% of speed tests fall in town areas.
- **Stall log by lifecycle stage:** Identified 5, Described 2, Interoperable 4, Catalogued 1, Accessible 9, AI-ready 7.
