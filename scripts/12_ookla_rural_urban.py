import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
# Internet speed per district, split into village (rural) and town (urban) areas, for the last 4 quarters
import os, math, duckdb, pandas as pd, geopandas as gpd, rasterio

S3 = "https://ookla-open-data.s3.amazonaws.com/parquet/performance"
LON0, LON1, LAT0, LAT1 = 77.0, 84.7, 23.8, 30.5
QUARTERS = [(2025, 2), (2025, 3), (2025, 4), (2026, 1)]
OUT = "ookla_up_rural_urban.csv"

def tile_xy(lon, lat, z):
    n = 2 ** z
    return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
def quadkey(x, y, z):
    return "".join(str((((y >> (z - i)) & 1) << 1) | ((x >> (z - i)) & 1)) for i in range(1, z + 1))
def prefixes(z=7):
    x0, y0 = tile_xy(LON0, LAT1, z); x1, y1 = tile_xy(LON1, LAT0, z)
    return sorted(quadkey(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1))
def centroid(qk):
    z = len(qk); x = y = 0
    for i, ch in enumerate(qk):
        b = int(ch); m = 1 << (z - 1 - i)
        if b & 1: x |= m
        if b & 2: y |= m
    n = 2 ** z
    return (x + 0.5) / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + 0.5) / n))))

d = gpd.read_parquet("LGD_Districts.parquet")
d = d[d.state_lgd == 9][["dtname", "dist_lgd", "geometry"]].to_crs(4326)
smod = rasterio.open("up_smod_2025.tif")
AREA = {11: "rural", 12: "rural", 13: "rural", 21: "urban", 22: "urban", 23: "urban", 30: "urban"}   # 10 = water

con = duckdb.connect(); con.execute("INSTALL httpfs; LOAD httpfs;")
where = " OR ".join(f"(quadkey >= '{p}' AND quadkey < '{p}4')" for p in prefixes())
out = []
for typ in ["mobile", "fixed"]:
    for year, q in QUARTERS:
        url = f"{S3}/type={typ}/year={year}/quarter={q}/{year}-{(q - 1) * 3 + 1:02d}-01_performance_{typ}_tiles.parquet"
        t = con.execute(f"SELECT quadkey, avg_d_kbps, tests FROM read_parquet('{url}') WHERE {where}").df()
        xy = [centroid(k) for k in t.quadkey]
        t["lon"] = [a for a, b in xy]; t["lat"] = [b for a, b in xy]
        t["smod"] = [v[0] for v in smod.sample(zip(t.lon, t.lat))]
        t["area"] = t.smod.map(AREA)
        pts = gpd.GeoDataFrame(t, geometry=gpd.points_from_xy(t.lon, t.lat), crs=4326)
        j = gpd.sjoin(pts, d, predicate="within").dropna(subset=["area"])
        j["w"] = j.avg_d_kbps * j.tests
        g = j.groupby(["dist_lgd", "dtname", "area"]).agg(tests=("tests", "sum"), w=("w", "sum"), tiles=("quadkey", "size")).reset_index()
        g["avg_download_mbps"] = g.w / g.tests / 1000
        g["type"], g["year"], g["quarter"] = typ, year, q
        out.append(g.drop(columns="w"))
        share = j.groupby("area").tests.sum() / j.tests.sum() * 100
        print(f"{typ} {year} Q{q}: tiles {len(j)} | tests in towns {share.get('urban', 0):.0f}% , villages {share.get('rural', 0):.0f}%")
res = pd.concat(out); res.to_csv(OUT, index=False)
print("Saved", OUT, "|", len(res), "rows")