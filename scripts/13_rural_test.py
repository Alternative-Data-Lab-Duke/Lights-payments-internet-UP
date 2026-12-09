import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd, numpy as np
o = pd.read_csv("ookla_up_rural_urban.csv")
# Average over the 4 quarters, weighting each quarter by its number of tests
o["w"] = o.avg_download_mbps * o.tests
s = o.groupby(["dist_lgd", "type", "area"]).agg(tests=("tests", "sum"), w=("w", "sum")).reset_index()
s["mbps"] = s.w / s.tests
wide = s.pivot_table(index="dist_lgd", columns=["type", "area"], values=["mbps", "tests"])
wide.columns = [f"{t}_{a}_{v}" for v, t, a in wide.columns]; wide = wide.reset_index()

d = pd.read_csv("equally_busy_with_census.csv").merge(wide, left_on="lgd_code", right_on="dist_lgd", how="left")
print("Districts:", len(d), "| median village mobile tests per district over 12 months:", int(d.mobile_rural_tests.median()),
      "| fewest:", int(d.mobile_rural_tests.min()))
print(f"Median mobile speed: towns {d.mobile_urban_mbps.median():.0f} Mbps | villages {d.mobile_rural_mbps.median():.0f} Mbps")

def link_after(y, x, controls, data):
    R = data[[y, x] + controls].rank()
    if not controls: return R[y].corr(R[x])
    A = np.column_stack([np.ones(len(R))] + [R[c] for c in controls])
    ry = R[y] - A @ np.linalg.lstsq(A, R[y], rcond=None)[0]
    rx = R[x] - A @ np.linalg.lstsq(A, R[x], rcond=None)[0]
    return np.corrcoef(ry, rx)[0, 1]

steps = [("nothing", []), ("brightness + literacy + urban share", ["lights", "literacy_2011", "urban_share_2011"])]
ok = d[d.mobile_rural_tests >= 100]          # only districts with enough village speed tests
print("Districts with at least 100 village mobile tests:", len(ok))
for y, x, label in [("shops_per_1000", "mobile_rural_mbps", "VILLAGE mobile speed vs PhonePe shops per 1,000 people"),
                    ("pay_per_person", "mobile_rural_mbps", "VILLAGE mobile speed vs PhonePe payments per person"),
                    ("shops_per_1000", "mobile_urban_mbps", "TOWN mobile speed vs PhonePe shops per 1,000 people")]:
    print(f"\n{label}")
    for name, ctl in steps:
        print(f"  after accounting for {name:38s}: {link_after(y, x, ctl, ok):.2f}")
d.round(2).to_csv("rural_urban_internet_by_district.csv", index=False)
print("\nSaved rural_urban_internet_by_district.csv")