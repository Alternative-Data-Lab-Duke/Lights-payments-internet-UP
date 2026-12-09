import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd
n = pd.read_csv("up_ntl_district_quarter.csv")
print("Columns:", list(n.columns))
print("Rows:", len(n), "| Districts:", n.lgd_code.nunique(), "| Quarters:", n.groupby(["year", "quarter"]).ngroups)
print("Empty light values:", int(n.ntl_mean.isna().sum()))
lk = pd.read_csv("up_district_lookup.csv")
print("Codes also in our lookup table:", n.lgd_code.drop_duplicates().isin(lk.lgd_district_code).sum(), "of", n.lgd_code.nunique())
print("\nShare of nights usable (average across districts), by year:")
n["usable_share"] = n.good_nights_mean / n.nights_in_quarter
print(n.groupby("year").usable_share.mean().round(2).to_string())
q = n[(n.year == 2026) & (n.quarter == 1)].sort_values("ntl_mean", ascending=False)
print("\nBrightest 5 districts, Jan-Mar 2026:"); print(q[["district", "ntl_mean"]].head(5).round(2).to_string(index=False))
print("Darkest 5 districts, Jan-Mar 2026:"); print(q[["district", "ntl_mean"]].tail(5).round(2).to_string(index=False))
print("\nUP average light by year:"); print(n.groupby("year").ntl_mean.mean().round(2).to_string())