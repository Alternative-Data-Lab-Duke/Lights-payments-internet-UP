import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
# Makes the final combined table: drops the two flawed per-user columns, puts columns in a clear order,
# and saves CSV + Excel (data sheet + column guide). Does not change v3.
import pandas as pd
d = pd.read_csv("up_combined_district_quarter_v3.csv")
d = d.drop(columns=["merchants_per_1000_users", "txn_per_user"])
order = ["lgd_code", "district", "district_name_phonepe", "year", "quarter",
         "ntl_mean", "ntl_sum", "good_nights_mean",
         "txn_count", "txn_value_inr", "registered_users", "registered_merchants",
         "population_est", "merchants_per_1000_people", "users_per_1000_people", "txn_per_person",
         "mobile_avg_download_mbps", "mobile_avg_upload_mbps", "mobile_avg_latency_ms", "mobile_tests",
         "fixed_avg_download_mbps", "fixed_avg_upload_mbps", "fixed_avg_latency_ms", "fixed_tests"]
assert sorted(order) == sorted(d.columns), set(d.columns) ^ set(order)
d = d[order].sort_values(["year", "quarter", "lgd_code"])

guide = pd.DataFrame([
 ("lgd_code", "Official district code from the Local Government Directory (LGD)", "code", "ramSeraph indian_admin_boundaries (community copy of LGD); 42 of 75 checked against a UP government PDF"),
 ("district", "District name as in the boundary file", "text", "ramSeraph indian_admin_boundaries"),
 ("district_name_phonepe", "District name exactly as PhonePe writes it", "text", "PhonePe Pulse"),
 ("year", "Calendar year", "year", ""),
 ("quarter", "Quarter: 1 = Jan-Mar, 2 = Apr-Jun, 3 = Jul-Sep, 4 = Oct-Dec", "1-4", ""),
 ("ntl_mean", "Average night-time light brightness across the district (cloud-free, good-quality nights only)", "NASA radiance units", "NASA Black Marble VNP46A2 via Google Earth Engine"),
 ("ntl_sum", "Total night-time brightness of the district (sum over pixels)", "NASA radiance units", "NASA Black Marble VNP46A2"),
 ("good_nights_mean", "Average number of usable nights per pixel in the quarter", "nights", "NASA Black Marble VNP46A2 quality flag"),
 ("txn_count", "Number of PhonePe UPI payments in the quarter (all types combined)", "count", "PhonePe Pulse, Sep 2026 release (commit 257bf38)"),
 ("txn_value_inr", "Value of PhonePe UPI payments in the quarter", "rupees", "PhonePe Pulse"),
 ("registered_users", "PhonePe registered users, running total (ever signed up)", "count", "PhonePe Pulse"),
 ("registered_merchants", "Shops ever signed up to PhonePe, running total; near zero in 2018", "count", "PhonePe Pulse"),
 ("population_est", "Estimated residents in the quarter: GHSL 2020/2025 interpolated, corrected to Census 2011 per district group", "people", "EU JRC GHSL GHS_POP + Census 2011"),
 ("merchants_per_1000_people", "PhonePe shops per 1,000 residents (main adoption measure)", "per 1,000", "Derived"),
 ("users_per_1000_people", "PhonePe users per 1,000 residents", "per 1,000", "Derived"),
 ("txn_per_person", "PhonePe payments per resident in the quarter", "per person", "Derived"),
 ("mobile_avg_download_mbps", "Average mobile download speed, weighted by number of tests", "Mbps", "Ookla open data (CC BY-NC-SA 4.0)"),
 ("mobile_avg_upload_mbps", "Average mobile upload speed, weighted by number of tests", "Mbps", "Ookla open data"),
 ("mobile_avg_latency_ms", "Average mobile delay (lower is better), weighted by tests", "milliseconds", "Ookla open data"),
 ("mobile_tests", "Number of mobile speed tests behind the averages", "count", "Ookla open data"),
 ("fixed_avg_download_mbps", "Average home broadband download speed, weighted by tests", "Mbps", "Ookla open data"),
 ("fixed_avg_upload_mbps", "Average home broadband upload speed, weighted by tests", "Mbps", "Ookla open data"),
 ("fixed_avg_latency_ms", "Average home broadband delay, weighted by tests", "milliseconds", "Ookla open data"),
 ("fixed_tests", "Number of home broadband speed tests behind the averages", "count", "Ookla open data"),
], columns=["column", "meaning", "unit", "source"])
about = pd.DataFrame({"item": ["Title", "Coverage", "Rows", "Made by", "License note", "Caution"],
    "value": ["Uttar Pradesh district panel: night lights, PhonePe payments, internet speed, population",
              "75 UP districts, Jan-Mar 2019 to Jan-Mar 2026 (29 quarters)",
              f"{len(d)} (one per district per quarter)",
              "Duke Alternative Data Lab, Data DHARA pilot, Dec 2026",
              "Contains Ookla data (CC BY-NC-SA 4.0): non-commercial use, share alike",
              "PhonePe covers one app only; shop and user counts are running totals; population is modelled"]})

d.to_csv("up_district_panel_final.csv", index=False)
with pd.ExcelWriter("up_district_panel_final.xlsx") as w:
    d.to_excel(w, sheet_name="data", index=False)
    guide.to_excel(w, sheet_name="column_guide", index=False)
    about.to_excel(w, sheet_name="about", index=False)
chk = pd.read_excel("up_district_panel_final.xlsx", sheet_name=None)
print({k: v.shape for k, v in chk.items()})
print("Empty cells:", int(d.isna().sum().sum()), "| columns:", len(d.columns))
