import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import pandas as pd
c = pd.read_csv("up_combined_district_quarter_v3.csv")
q1 = c[c.quarter == 1].copy()          # use Jan-Mar of each year so seasons don't distort the comparison

print("UP as a whole, Jan-Mar of each year:")
up = q1.groupby("year").agg(shops=("registered_merchants", "sum"), people=("population_est", "sum"),
                            payments=("txn_count", "sum"), lights=("ntl_mean", "mean"))
up["shops_per_1000"] = up.shops / up.people * 1000
up["payments_per_person"] = up.payments / up.people
print(up[["shops_per_1000", "payments_per_person", "lights"]].round(2).to_string())

a, b = 2021, 2026
w = q1[q1.year.isin([a, b])].pivot_table(index=["lgd_code", "district"], columns="year",
                                          values=["merchants_per_1000_people", "ntl_mean"]).reset_index()
w.columns = ["lgd_code", "district", f"shops_{a}", f"shops_{b}", f"lights_{a}", f"lights_{b}"]
w["shops_added_per_1000"] = w[f"shops_{b}"] - w[f"shops_{a}"]
w["rank_2021"] = w[f"shops_{a}"].rank(ascending=False).astype(int)
w["rank_2026"] = w[f"shops_{b}"].rank(ascending=False).astype(int)
w["rank_added"] = w.shops_added_per_1000.rank(ascending=False).astype(int)
cols = ["district", f"shops_{a}", f"shops_{b}", "shops_added_per_1000", "rank_2021", "rank_2026"]
print(f"\nMost PhonePe shops added per 1,000 people, Jan-Mar {a} to Jan-Mar {b}:")
print(w.sort_values("shops_added_per_1000", ascending=False)[cols].head(5).round(1).to_string(index=False))
print("\nFewest added:")
print(w.sort_values("shops_added_per_1000")[cols].head(5).round(1).to_string(index=False))
print("\nOur two lagging districts:")
for n in ["Kaushambi", "Rampur"]:
    r = w[w.district == n].iloc[0]
    print(f"  {n}: {r[f'shops_{a}']:.1f} -> {r[f'shops_{b}']:.1f} shops per 1,000 | rank {r.rank_2021} -> {r.rank_2026} of 75 | rank for shops added: {r.rank_added} of 75")
print("\nDo districts that started low catch up? (link between 2021 level and shops added; negative = catching up):",
      round(w[f"shops_{a}"].corr(w.shops_added_per_1000, method="spearman"), 2))
w.round(2).to_csv("trends_2021_2026.csv", index=False)
print("Saved trends_2021_2026.csv")