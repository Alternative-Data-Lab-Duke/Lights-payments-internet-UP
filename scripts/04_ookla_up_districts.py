import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import os, math, urllib.request, duckdb, pandas as pd, geopandas as gpd

BOUNDS_URL = "https://github.com/ramSeraph/indian_admin_boundaries/releases/download/districts/LGD_Districts.parquet"
BOUNDS = "LGD_Districts.parquet"
OUT = "ookla_up_district_quarter.csv"
S3 = "https://ookla-open-data.s3.amazonaws.com/parquet/performance"
LON0, LON1, LAT0, LAT1 = 77.0, 84.7, 23.8, 30.5

def tile_xy(lon, lat, z):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y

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
    lon = (x + 0.5) / n * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + 0.5) / n))))
    return lon, lat

if not os.path.exists(BOUNDS):
    print("Downloading district boundaries ..."); urllib.request.urlretrieve(BOUNDS_URL, BOUNDS)
d = gpd.read_parquet(BOUNDS)
d = d[d.state_lgd == 9][["dtname", "dist_lgd", "geometry"]].to_crs(4326)
assert len(d) == 75, len(d)

done = set()
if os.path.exists(OUT):
    prev = pd.read_csv(OUT); done = set(zip(prev.type, prev.year, prev.quarter))
con = duckdb.connect(); con.execute("INSTALL httpfs; LOAD httpfs;")
pre = prefixes()
where = " OR ".join(f"(quadkey >= '{p}' AND quadkey < '{p}4')" for p in pre)
checked = False
for typ in ["mobile", "fixed"]:
    for year in range(2019, 2027):
        for q in range(1, 5):
            if (year, q) > (2026, 1) or (typ, year, q) in done: continue
            month = (q - 1) * 3 + 1
            url = f"{S3}/type={typ}/year={year}/quarter={q}/{year}-{month:02d}-01_performance_{typ}_tiles.parquet"
            try:
                t = con.execute(f"""SELECT quadkey, tile, avg_d_kbps, avg_u_kbps, avg_lat_ms, tests, devices
                                    FROM read_parquet('{url}') WHERE {where}""").df()
            except Exception as e:
                print(typ, year, q, "FAILED:", str(e)[:150]); continue
            xy = [centroid(k) for k in t.quadkey]
            t["lon"] = [a for a, b in xy]; t["lat"] = [b for a, b in xy]
            if not checked:
                s = gpd.GeoSeries.from_wkt(t.tile.head(200)).centroid
                err = max(abs(s.x - t.lon.head(200)).max(), abs(s.y - t.lat.head(200)).max())
                print("centroid check, max error in degrees:", err); assert err < 1e-4; checked = True
            pts = gpd.GeoDataFrame(t.drop(columns="tile"), geometry=gpd.points_from_xy(t.lon, t.lat), crs=4326)
            j = gpd.sjoin(pts, d, predicate="within")
            j["w_d"] = j.avg_d_kbps * j.tests; j["w_u"] = j.avg_u_kbps * j.tests; j["w_l"] = j.avg_lat_ms * j.tests
            g = j.groupby(["dtname", "dist_lgd"]).agg(tiles=("quadkey", "size"), tests=("tests", "sum"),
                    devices=("devices", "sum"), w_d=("w_d", "sum"), w_u=("w_u", "sum"), w_l=("w_l", "sum")).reset_index()
            g["avg_download_mbps"] = g.w_d / g.tests / 1000; g["avg_upload_mbps"] = g.w_u / g.tests / 1000
            g["avg_latency_ms"] = g.w_l / g.tests
            g = g.drop(columns=["w_d", "w_u", "w_l"]); g.insert(0, "quarter", q); g.insert(0, "year", year); g.insert(0, "type", typ)
            g.to_csv(OUT, mode="a", header=not os.path.exists(OUT), index=False)
            print(typ, year, f"Q{q}", "tiles in UP:", len(j), "districts:", g.dist_lgd.nunique(), "tests:", int(g.tests.sum()))
print("Done. Output:", os.path.abspath(OUT))