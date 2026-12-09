import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import urllib.request, os, shutil, geopandas as gpd
URL = "https://github.com/ramSeraph/indian_admin_boundaries/releases/download/districts/LGD_Districts.parquet"
if not os.path.exists("LGD_Districts.parquet"): urllib.request.urlretrieve(URL, "LGD_Districts.parquet")
d = gpd.read_parquet("LGD_Districts.parquet")
up = d[d.state_lgd == 9][["dtname", "dist_lgd", "dtcode11", "geometry"]].rename(
    columns={"dtname": "district", "dist_lgd": "lgd_code", "dtcode11": "cen11_code"}).to_crs(4326)
assert len(up) == 75
os.makedirs("up_districts_lgd", exist_ok=True)
up.to_file("up_districts_lgd/up_districts_lgd.shp")
shutil.make_archive("up_districts_lgd", "zip", "up_districts_lgd")
print("Made", os.path.abspath("up_districts_lgd.zip"))