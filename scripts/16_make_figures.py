import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
# Draws the three figures used in the README into docs/figures/.
# Needs data/up_district_panel_final.csv (from 15_make_final_table.py) and data/LGD_Districts.parquet (from 01_make_up_shapefile.py).
import pandas as pd, geopandas as gpd, numpy as np, matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

OUT = os.path.join("..", "docs", "figures"); os.makedirs(OUT, exist_ok=True)
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#c8c8c8", "axes.labelcolor": "#666666",
                     "xtick.color": "#666666", "ytick.color": "#666666", "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white"})
INK, INK2, BLUE = "#191919", "#666666", "#257de0"
d = pd.read_csv("up_district_panel_final.csv")

# 1. Map: PhonePe shops per 1,000 people, Jan-Mar 2026
g = gpd.read_parquet("LGD_Districts.parquet")
g = g[g.state_lgd == 9].to_crs(32644)
q = d[(d.year == 2026) & (d.quarter == 1)][["lgd_code", "district", "merchants_per_1000_people"]]
m = g.merge(q, left_on="dist_lgd", right_on="lgd_code"); assert len(m) == 75
bins = [0, 20, 25, 30, 40, 200]; cols = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
fig, ax = plt.subplots(figsize=(10, 8.6))
m.plot(column="merchants_per_1000_people", cmap=ListedColormap(cols), norm=BoundaryNorm(bins, 5), ax=ax, edgecolor="white", linewidth=0.8)
x0, y0, x1, y1 = m.total_bounds
ax.set_xlim(x0 - 230000, x1 + 60000); ax.set_ylim(y0 - 110000, y1 + 70000); ax.set_axis_off()
def lab(name, text, tx, ty, ha):
    r = m[m.district == name].iloc[0]; c = r.geometry.representative_point()
    ax.annotate(text.format(v=r.merchants_per_1000_people), xy=(c.x, c.y), xytext=(tx, ty), fontsize=10, color=INK, ha=ha, va="center",
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.9, shrinkA=2, shrinkB=0))
    ax.plot(c.x, c.y, "o", ms=3.5, color=INK, zorder=5)
lab("Gautam Buddha Nagar", "Noida (Gautam Buddha Nagar)\n{v:.0f} per 1,000: highest", x0 - 20000, y1 - 230000, "right")
lab("Rampur", "Rampur\n{v:.0f} per 1,000", x0 + 380000, y1 + 30000, "center")
lab("Lucknow", "Lucknow\n{v:.0f} per 1,000", x0 + 640000, y1 - 40000, "center")
lab("Kaushambi", "Kaushambi\n{v:.0f} per 1,000: lowest", x0 + 610000, y0 - 60000, "center")
ax.legend([Patch(facecolor=c, edgecolor="none") for c in cols], ["under 20", "20 to 25", "25 to 30", "30 to 40", "40 or more"],
          title="Shops on PhonePe\nper 1,000 people", loc="lower left", bbox_to_anchor=(0.0, 0.12), frameon=False, fontsize=10, title_fontsize=10.5)
fig.suptitle("PhonePe shops per 1,000 people, Uttar Pradesh districts, Jan to Mar 2026", x=0.03, y=0.96, ha="left", fontsize=13.5, color=INK)
fig.text(0.03, 0.03, "Sources: PhonePe Pulse (shops ever registered); population from EU GHSL corrected to Census 2011; boundaries: ramSeraph (CC0).", fontsize=8.5, color=INK2)
fig.savefig(os.path.join(OUT, "map_shops_per_1000_2026q1.png"), dpi=200, bbox_inches="tight"); plt.close(fig)

# 2. UP-wide growth, Jan-Mar each year
q1 = d[d.quarter == 1].groupby("year").agg(s=("registered_merchants", "sum"), p=("population_est", "sum"))
q1["v"] = q1.s / q1.p * 1000
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.plot(q1.index, q1.v, color=BLUE, lw=2, marker="o", ms=6, markeredgecolor="white", markeredgewidth=1.5)
for y in [q1.index.min(), q1.index.max()]:
    ax.annotate(f"{q1.v[y]:.1f}" if y == q1.index.min() else f"{q1.v[y]:.0f}", (y, q1.v[y]), textcoords="offset points",
                xytext=(0, 9), ha="center", color=INK, fontsize=10.5)
ax.set_ylim(0, 40); ax.set_xticks(q1.index); ax.grid(axis="y", color="#eeeeee"); ax.set_axisbelow(True)
ax.set_ylabel("Shops per 1,000 people")
ax.set_title("UP-wide: shops on PhonePe per 1,000 people (Jan to Mar each year)", loc="left", fontsize=12.5, color=INK)
fig.text(0.01, -0.03, "Shops ever registered on PhonePe (running total). Source: PhonePe Pulse; population from GHSL corrected to Census 2011.", fontsize=8.5, color=INK2)
fig.savefig(os.path.join(OUT, "growth_shops_per_1000.png"), dpi=200, bbox_inches="tight"); plt.close(fig)

# 3. Internet link before and after adjustments (values printed by 11_more_controls.py)
steps = ["No adjustment", "After accounting for\nhow busy (night lights)", "...and literacy", "...and how urban"]
vals = [0.64, 0.52, 0.49, 0.03]
fig, ax = plt.subplots(figsize=(8, 3.8))
yy = np.arange(len(steps))[::-1]
ax.barh(yy, vals, color=BLUE, height=0.55)
for yi, v in zip(yy, vals): ax.text(v + 0.012, yi, f"{v:.2f}", va="center", color=INK, fontsize=10.5)
ax.set_yticks(yy); ax.set_yticklabels(steps, color=INK); ax.set_xlim(0, 1)
ax.set_xlabel("Strength of link (0 = none, 1 = perfect)")
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.set_title("Does faster mobile internet go with more PhonePe shops?", loc="left", fontsize=12.5, color=INK)
fig.text(0.01, -0.06, "Rank correlation across 75 districts, Apr 2025 to Mar 2026. Once urban share is accounted for, the link disappears.", fontsize=8.5, color=INK2)
fig.savefig(os.path.join(OUT, "internet_link_shrinks.png"), dpi=200, bbox_inches="tight"); plt.close(fig)
print("Saved 3 figures to docs/figures/")
