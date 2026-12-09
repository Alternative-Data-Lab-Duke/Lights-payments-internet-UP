import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd, numpy as np

# 1. Literacy and urban share from Census 2011, for each district group (new districts share their parent's figures)
x = pd.read_excel("2011-IndiaStateDist-0000.xlsx", sheet_name="Data", dtype=str)
x = x[(x.State.astype(int) == 9) & (x.Level == "DISTRICT")].copy()
for col in ["TOT_P", "P_06", "P_LIT"]: x[col] = x[col].astype(int)
x["cen11"] = x.District.astype(int)
tot = x[x.TRU == "Total"][["cen11", "TOT_P", "P_06", "P_LIT"]]
urb = x[x.TRU == "Urban"][["cen11", "TOT_P"]].rename(columns={"TOT_P": "URB_P"})
cen = tot.merge(urb, on="cen11")

group_of = {"Amethi": "Sultanpur+Rae Bareli+Amethi", "Sultanpur": "Sultanpur+Rae Bareli+Amethi",
            "Rae Bareli": "Sultanpur+Rae Bareli+Amethi", "Hapur": "Ghaziabad+Hapur", "Ghaziabad": "Ghaziabad+Hapur",
            "Shamli": "Muzaffarnagar+Shamli", "Muzaffarnagar": "Muzaffarnagar+Shamli",
            "Sambhal": "Moradabad+Budaun+Sambhal", "Moradabad": "Moradabad+Budaun+Sambhal", "Budaun": "Moradabad+Budaun+Sambhal"}
lk = pd.read_csv("up_district_lookup.csv")
lk["group"] = lk.district_name_boundary_file.map(lambda n: group_of.get(n, n))
old = lk[~lk.district_name_boundary_file.isin(["Amethi", "Hapur", "Shamli", "Sambhal"])]
cen = cen.merge(old[["census2011_district_code", "group"]], left_on="cen11", right_on="census2011_district_code")
g = cen.groupby("group")[["TOT_P", "P_06", "P_LIT", "URB_P"]].sum()
g["literacy_2011"] = g.P_LIT / (g.TOT_P - g.P_06) * 100        # literacy rate, people aged 7 and over
g["urban_share_2011"] = g.URB_P / g.TOT_P * 100
lk = lk.merge(g[["literacy_2011", "urban_share_2011"]], left_on="group", right_index=True)
print("Districts with census controls:", lk.literacy_2011.notna().sum(), "of 75")
print(f"Literacy ranges from {lk.literacy_2011.min():.0f}% to {lk.literacy_2011.max():.0f}% | urban share from {lk.urban_share_2011.min():.0f}% to {lk.urban_share_2011.max():.0f}%")

# 2. Join with the last-4-quarters table from equally_busy.py
d = pd.read_csv("equally_busy_last4q.csv").merge(lk[["lgd_district_code", "literacy_2011", "urban_share_2011"]],
                                                 left_on="lgd_code", right_on="lgd_district_code")

def link_after(y, x, controls):
    # rank everything, remove what the controls explain from both, then see what link is left
    R = d[[y, x] + controls].rank()
    if not controls: return R[y].corr(R[x])
    A = np.column_stack([np.ones(len(R))] + [R[c] for c in controls])
    ry = R[y] - A @ np.linalg.lstsq(A, R[y], rcond=None)[0]
    rx = R[x] - A @ np.linalg.lstsq(A, R[x], rcond=None)[0]
    return np.corrcoef(ry, rx)[0, 1]

steps = [("nothing", []), ("brightness", ["lights"]), ("brightness + literacy", ["lights", "literacy_2011"]),
         ("brightness + literacy + urban share", ["lights", "literacy_2011", "urban_share_2011"])]
for y, x, label in [("shops_per_1000", "mobile_mbps", "Mobile speed vs PhonePe shops per 1,000 people"),
                    ("shops_per_1000", "fixed_mbps", "Broadband speed vs PhonePe shops per 1,000 people"),
                    ("pay_per_person", "mobile_mbps", "Mobile speed vs PhonePe payments per person")]:
    print(f"\n{label}")
    for name, ctl in steps:
        print(f"  after accounting for {name:38s}: {link_after(y, x, ctl):.2f}")

print("\nHow the other factors link to shops per 1,000 people (no adjustments):")
for col in ["lights", "literacy_2011", "urban_share_2011", "mobile_mbps"]:
    print(f"  {col:18s}: {d[col].corr(d.shops_per_1000, method='spearman'):.2f}")
d.round(2).to_csv("equally_busy_with_census.csv", index=False)
print("\nSaved equally_busy_with_census.csv")