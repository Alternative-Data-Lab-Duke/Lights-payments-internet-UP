import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd

# 1. Official Census 2011 population for UP's districts
c = pd.read_excel("2011-IndiaStateDist-0000.xlsx", sheet_name="Data", dtype=str)
c = c[(c.State.astype(int) == 9) & (c.TRU == "Total")]
up_total_census = int(c[c.Level == "STATE"].TOT_P.iloc[0])
d = c[c.Level == "DISTRICT"].copy()
d["cen11"] = d.District.astype(int); d["census_2011"] = d.TOT_P.astype(int)
r = pd.read_excel("2011-IndiaStateDist-0000.xlsx", sheet_name="Data", dtype=str)
r = r[(r.State.astype(int) == 9) & (r.Level == "DISTRICT") & (r.TRU == "Rural")]
d = d.merge(pd.DataFrame({"cen11": r.District.astype(int), "rural": r.TOT_P.astype(int)}), on="cen11")
print("Census 2011: UP total", f"{up_total_census:,}", "| districts in census:", len(d))

# 2. GHSL estimate for 2011 = 2010 figure + one fifth of the change to 2015
g = pd.read_csv("up_population_ghsl_2010_2015.csv").pivot(index="lgd_code", columns="year", values="sum").reset_index()
g["ghsl_2011"] = g[2010] + (g[2015] - g[2010]) / 5
lk = pd.read_csv("up_district_lookup.csv")[["lgd_district_code", "district_name_boundary_file", "census2011_district_code"]]
g = g.merge(lk, left_on="lgd_code", right_on="lgd_district_code")
print("GHSL 2011 estimate: UP total", f"{g.ghsl_2011.sum():,.0f}",
      f"({(g.ghsl_2011.sum() / up_total_census - 1) * 100:+.1f}% vs census)")

# 3. Today's 75 districts vs 2011's 71: 4 new districts were carved out after the census.
#    Put each new district back with the district(s) it came from, so we compare like with like.
#    Amethi came from Sultanpur and Rae Bareli; Hapur from Ghaziabad; Shamli from Muzaffarnagar;
#    Sambhal from Moradabad (Budaun grouped too, to be safe).
group_of = {"Amethi": "Sultanpur+Rae Bareli+Amethi", "Sultanpur": "Sultanpur+Rae Bareli+Amethi",
            "Rae Bareli": "Sultanpur+Rae Bareli+Amethi", "Hapur": "Ghaziabad+Hapur", "Ghaziabad": "Ghaziabad+Hapur",
            "Shamli": "Muzaffarnagar+Shamli", "Muzaffarnagar": "Muzaffarnagar+Shamli",
            "Sambhal": "Moradabad+Budaun+Sambhal", "Moradabad": "Moradabad+Budaun+Sambhal", "Budaun": "Moradabad+Budaun+Sambhal"}
g["group"] = g.district_name_boundary_file.map(lambda n: group_of.get(n, n))
cen_group = g[~g.district_name_boundary_file.isin(["Amethi", "Hapur", "Shamli", "Sambhal"])][["census2011_district_code", "group"]]
d = d.merge(cen_group, left_on="cen11", right_on="census2011_district_code", how="left")
print("Census districts not matched to a group:", int(d.group.isna().sum()))

cmp = g.groupby("group").ghsl_2011.sum().to_frame().join(d.groupby("group")[["census_2011", "rural"]].sum())
cmp["diff_pct"] = (cmp.ghsl_2011 / cmp.census_2011 - 1) * 100
cmp["rural_share"] = cmp.rural / cmp.census_2011 * 100
print("Groups compared:", len(cmp))
print("\nRank agreement (1.00 = same order of big and small districts):", round(cmp.ghsl_2011.corr(cmp.census_2011, method="spearman"), 3))
print("Typical gap (median, ignoring sign):", round(cmp.diff_pct.abs().median(), 1), "%")
print("Groups off by more than 10%:", int((cmp.diff_pct.abs() > 10).sum()), "of", len(cmp))
print("\nBiggest gaps:")
print(cmp.reindex(cmp.diff_pct.abs().sort_values(ascending=False).index)[["census_2011", "ghsl_2011", "diff_pct", "rural_share"]]
      .head(8).round(1).to_string())
print("\nRural bias test: do more rural districts come out lower in GHSL? (negative = yes):",
      round(cmp.diff_pct.corr(cmp.rural_share, method="spearman"), 2))
cmp.round(1).to_csv("census_vs_ghsl_2011.csv")
print("\nSaved census_vs_ghsl_2011.csv")