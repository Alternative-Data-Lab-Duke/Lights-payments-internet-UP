import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd, numpy as np
c = pd.read_csv("up_combined_district_quarter_v3.csv")

# Use the last 4 quarters (Apr 2025 to Mar 2026) averaged, so one noisy quarter can't drive the result
c["t"] = c.year * 10 + c.quarter
last4 = sorted(c.t.unique())[-4:]
d = c[c.t.isin(last4)].groupby(["lgd_code", "district"]).agg(
    lights=("ntl_mean", "mean"), shops_per_1000=("merchants_per_1000_people", "mean"),
    pay_per_person=("txn_per_person", "mean"), mobile_mbps=("mobile_avg_download_mbps", "mean"),
    fixed_mbps=("fixed_avg_download_mbps", "mean"), mobile_tests=("mobile_tests", "sum")).reset_index()
print("Quarters used:", [f"{t // 10} Q{t % 10}" for t in last4], "| districts:", len(d))

# Test A: split districts into 3 equal groups by brightness, then compare faster vs slower internet inside each group
d["busy_group"] = pd.qcut(d.lights.rank(method="first"), 3, labels=["quieter", "middle", "busiest"])
print("\nTest A: inside each brightness group, do districts with faster mobile internet have more PhonePe shops per 1,000 people?")
for g, s in d.groupby("busy_group", observed=True):
    fast = s.mobile_mbps >= s.mobile_mbps.median()
    a, b = s[fast].shops_per_1000.median(), s[~fast].shops_per_1000.median()
    print(f"  {g:8s} ({len(s)} districts): faster internet half = {a:5.1f} shops | slower half = {b:5.1f} shops | difference {a - b:+5.1f}")

# Test B: the link between internet and shops after taking brightness out of both (ranks, so big cities can't dominate)
def leftover(y, x):
    ry, rx = y.rank(), x.rank()
    slope, icept = np.polyfit(rx, ry, 1)
    return ry - (slope * rx + icept)
print("\nTest B: link with shops per 1,000 people, before and after taking brightness into account (0 = no link, 1 = perfect)")
for col, label in [("mobile_mbps", "mobile speed"), ("fixed_mbps", "broadband speed")]:
    before = d[col].corr(d.shops_per_1000, method="spearman")
    after = np.corrcoef(leftover(d[col], d.lights), leftover(d.shops_per_1000, d.lights))[0, 1]
    print(f"  {label:16s} before: {before:.2f} | after: {after:.2f}")
before = d.mobile_mbps.corr(d.pay_per_person, method="spearman")
after = np.corrcoef(leftover(d.mobile_mbps, d.lights), leftover(d.pay_per_person, d.lights))[0, 1]
print(f"  mobile speed vs payments per person  before: {before:.2f} | after: {after:.2f}")

d.round(2).to_csv("equally_busy_last4q.csv", index=False)
print("\nSaved equally_busy_last4q.csv")