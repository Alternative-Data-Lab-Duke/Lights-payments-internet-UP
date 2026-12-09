import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd
pop = pd.read_csv("up_population_ghsl.csv").rename(columns={"sum": "population"})
print("Population file:", len(pop), "rows |", pop.lgd_code.nunique(), "districts | years", [int(y) for y in sorted(pop.year.unique())])
tot = pop.groupby("year").population.sum()
for y, v in tot.items(): print(f"  UP total {y}: {v/1e7:.1f} crore")
print("  (Census 2011 UP total was about 20 crore)")

# Population for each quarter: straight line between the 2020 and 2025 estimates, extended to 2019 and 2026
w = pop.pivot(index="lgd_code", columns="year", values="population").reset_index()
c = pd.read_csv("up_combined_district_quarter.csv").merge(w, on="lgd_code", how="left")
t = c.year + (c.quarter - 1) / 4 + 0.125          # middle of the quarter, in years
c["population_est"] = c[2020] + (c[2025] - c[2020]) * (t - 2020) / 5
c = c.drop(columns=[2020, 2025])
c["merchants_per_1000_people"] = c.registered_merchants / c.population_est * 1000
c["users_per_1000_people"] = c.registered_users / c.population_est * 1000
c["txn_per_person"] = c.txn_count / c.population_est
c.to_csv("up_combined_district_quarter_v2.csv", index=False)
print("\nSaved up_combined_district_quarter_v2.csv:", len(c), "rows | empty population cells:", int(c.population_est.isna().sum()))

q = c[(c.year == 2026) & (c.quarter == 1)].copy()
q["light_rank"] = q.ntl_mean.rank(ascending=False)
q["merchant_rank"] = q.merchants_per_1000_people.rank(ascending=False)
q["mobile_speed_rank"] = q.mobile_avg_download_mbps.rank(ascending=False)
print("\nGautam Buddha Nagar check (rank out of 75, 1 = most shops per person):",
      int(q.loc[q.district == "Gautam Buddha Nagar", "merchant_rank"].iloc[0]))
flag = q[(q.light_rank <= 37) & (q.merchant_rank > 56)]
print("\nJan-Mar 2026: brighter-than-median districts in the bottom quarter for PhonePe shops per 1,000 people:")
print(flag[["district", "ntl_mean", "merchants_per_1000_people", "mobile_avg_download_mbps", "mobile_tests", "mobile_speed_rank"]]
      .round(1).sort_values("merchants_per_1000_people").to_string(index=False))
print("\nTop 5 and bottom 5 for PhonePe shops per 1,000 people, Jan-Mar 2026:")
s = q.sort_values("merchants_per_1000_people", ascending=False)[["district", "merchants_per_1000_people"]].round(1)
print(s.head(5).to_string(index=False)); print("..."); print(s.tail(5).to_string(index=False))
print("\nRank correlation across the 75 districts, Jan-Mar 2026:")
print(q[["ntl_mean", "merchants_per_1000_people", "users_per_1000_people", "txn_per_person", "mobile_avg_download_mbps", "fixed_avg_download_mbps"]]
      .corr(method="spearman").round(2).to_string())