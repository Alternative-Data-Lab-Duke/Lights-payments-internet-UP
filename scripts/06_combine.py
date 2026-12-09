import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd
p = pd.read_csv("pulse_up_districts_with_lgd.csv").rename(columns={"lgd_district_code": "lgd_code"})
n = pd.read_csv("up_ntl_district_quarter.csv")[["lgd_code", "district", "year", "quarter", "ntl_mean", "ntl_sum", "good_nights_mean"]]
o = pd.read_csv("ookla_up_district_quarter.csv").rename(columns={"dist_lgd": "lgd_code"})
wide = o.pivot_table(index=["lgd_code", "year", "quarter"], columns="type",
                     values=["avg_download_mbps", "avg_upload_mbps", "avg_latency_ms", "tests"])
wide.columns = [f"{t}_{v}" for v, t in wide.columns]; wide = wide.reset_index()

c = n.merge(p, on=["lgd_code", "year", "quarter"], how="inner").merge(wide, on=["lgd_code", "year", "quarter"], how="inner")
c["merchants_per_1000_users"] = c.registered_merchants / c.registered_users * 1000
c["txn_per_user"] = c.txn_count / c.registered_users
first = ["lgd_code", "district", "district_name_phonepe", "year", "quarter"]
c = c[first + [x for x in c.columns if x not in first]].sort_values(["year", "quarter", "lgd_code"])
c.to_csv("up_combined_district_quarter.csv", index=False)
print("Combined rows:", len(c), "| Districts:", c.lgd_code.nunique(), "| Quarters:", c.groupby(["year", "quarter"]).ngroups,
      "| From", f"{c.year.iloc[0]} Q{c.quarter.iloc[0]}", "to", f"{c.year.iloc[-1]} Q{c.quarter.iloc[-1]}")
print("Empty cells:", int(c.isna().sum().sum()))

# First look, one quarter only. A pattern to investigate, not a finding.
q = c[(c.year == 2026) & (c.quarter == 1)].copy()
q["light_rank"] = q.ntl_mean.rank(ascending=False)
q["merchant_rank"] = q.merchants_per_1000_users.rank(ascending=False)
q["mobile_speed_rank"] = q.mobile_avg_download_mbps.rank(ascending=False)
flag = q[(q.light_rank <= 37) & (q.merchant_rank > 56)]
print("\nJan-Mar 2026: brighter-than-median districts in the bottom quarter for PhonePe merchants per 1,000 users:")
print(flag[["district", "ntl_mean", "merchants_per_1000_users", "mobile_avg_download_mbps", "mobile_tests", "mobile_speed_rank"]]
      .round(1).sort_values("merchants_per_1000_users").to_string(index=False))
print("\nRank correlation across the 75 districts, Jan-Mar 2026:")
print(q[["ntl_mean", "merchants_per_1000_users", "txn_per_user", "mobile_avg_download_mbps", "fixed_avg_download_mbps"]]
      .corr(method="spearman").round(2).to_string())