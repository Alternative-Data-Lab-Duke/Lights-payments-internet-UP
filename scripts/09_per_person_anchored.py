import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd

# How far GHSL was from the census in 2011, for each district group (from census_check.py)
cmp = pd.read_csv("census_vs_ghsl_2011.csv")
cmp["factor"] = cmp.census_2011 / cmp.ghsl_2011
group_of = {"Amethi": "Sultanpur+Rae Bareli+Amethi", "Sultanpur": "Sultanpur+Rae Bareli+Amethi",
            "Rae Bareli": "Sultanpur+Rae Bareli+Amethi", "Hapur": "Ghaziabad+Hapur", "Ghaziabad": "Ghaziabad+Hapur",
            "Shamli": "Muzaffarnagar+Shamli", "Muzaffarnagar": "Muzaffarnagar+Shamli",
            "Sambhal": "Moradabad+Budaun+Sambhal", "Moradabad": "Moradabad+Budaun+Sambhal", "Budaun": "Moradabad+Budaun+Sambhal"}

pop = pd.read_csv("up_population_ghsl.csv").rename(columns={"sum": "population"})
pop["group"] = pop.district.map(lambda n: group_of.get(n, n))
pop = pop.merge(cmp[["group", "factor"]], on="group", how="left")
print("Districts without a census factor:", int(pop.factor.isna().sum()))
pop["population_anchored"] = pop.population * pop.factor
for y, s in pop.groupby("year"):
    print(f"UP total {y}: GHSL {s.population.sum()/1e7:.1f} crore -> anchored {s.population_anchored.sum()/1e7:.1f} crore")
big = pop[pop.year == 2025].assign(change_pct=lambda x: (x.factor - 1) * 100)
print("\nDistricts whose population moved by more than 10%:")
print(big[big.change_pct.abs() > 10][["district", "change_pct"]].round(1).sort_values("change_pct").to_string(index=False))

# Same steps as per_person.py, using the anchored population
w = pop.pivot(index="lgd_code", columns="year", values="population_anchored").reset_index()
c = pd.read_csv("up_combined_district_quarter.csv").merge(w, on="lgd_code", how="left")
t = c.year + (c.quarter - 1) / 4 + 0.125
c["population_est"] = c[2020] + (c[2025] - c[2020]) * (t - 2020) / 5
c = c.drop(columns=[2020, 2025])
c["merchants_per_1000_people"] = c.registered_merchants / c.population_est * 1000
c["users_per_1000_people"] = c.registered_users / c.population_est * 1000
c["txn_per_person"] = c.txn_count / c.population_est
c.to_csv("up_combined_district_quarter_v3.csv", index=False)
print("\nSaved up_combined_district_quarter_v3.csv:", len(c), "rows | empty population cells:", int(c.population_est.isna().sum()))

q = c[(c.year == 2026) & (c.quarter == 1)].copy()
q["light_rank"] = q.ntl_mean.rank(ascending=False)
q["merchant_rank"] = q.merchants_per_1000_people.rank(ascending=False)
q["mobile_speed_rank"] = q.mobile_avg_download_mbps.rank(ascending=False)
flag = q[(q.light_rank <= 37) & (q.merchant_rank > 56)]
print("\nJan-Mar 2026: brighter-than-median districts in the bottom quarter for PhonePe shops per 1,000 people:")
print(flag[["district", "ntl_mean", "merchants_per_1000_people", "merchant_rank", "mobile_avg_download_mbps", "mobile_speed_rank"]]
      .round(1).sort_values("merchants_per_1000_people").to_string(index=False))
for n in ["Kaushambi", "Rampur", "Amroha"]:
    print(f"  {n}: rank {int(q.loc[q.district == n, 'merchant_rank'].iloc[0])} of 75 for shops per 1,000 people")
print("\nRank correlation across the 75 districts, Jan-Mar 2026:")
print(q[["ntl_mean", "merchants_per_1000_people", "txn_per_person", "mobile_avg_download_mbps", "fixed_avg_download_mbps"]]
      .corr(method="spearman").round(2).to_string())