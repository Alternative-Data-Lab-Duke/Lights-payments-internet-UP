import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import os, json, zipfile, urllib.request, pandas as pd

COMMIT = "257bf38e3095020f9f516c4c72c10bdc348781b1"   # PhonePe Pulse, September 2026 release
ZIP = "pulse.zip"
if not os.path.exists(ZIP):
    print("Downloading PhonePe Pulse (pinned to the Sep 2026 release) ...")
    urllib.request.urlretrieve(f"https://github.com/PhonePe/pulse/archive/{COMMIT}.zip", ZIP)
z = zipfile.ZipFile(ZIP)
base = f"pulse-{COMMIT}/data/map/{{}}/hover/country/india/state/uttar-pradesh/{{}}/{{}}.json"

rows = {}
for y in range(2018, 2027):
    for q in range(1, 5):
        try:
            t = json.loads(z.read(base.format("transaction", y, q)))["data"]["hoverDataList"]
        except KeyError:
            continue
        for d in t:
            m = [x for x in d["metric"] if x["type"] == "TOTAL"][0]
            rows[(d["name"], y, q)] = {"txn_count": m["count"], "txn_value_inr": m["amount"]}
        for kind, col in [("user", "registered_users"), ("merchant", "registered_merchants")]:
            h = json.loads(z.read(base.format(kind, y, q)))["data"]["hoverData"]
            for n, v in h.items():
                rows.setdefault((n, y, q), {})[col] = v.get("registeredCount")

df = pd.DataFrame([{"district_name_phonepe": n, "year": y, "quarter": q, **v} for (n, y, q), v in rows.items()])
df = df.sort_values(["year", "quarter", "district_name_phonepe"])[
    ["district_name_phonepe", "year", "quarter", "txn_count", "txn_value_inr", "registered_users", "registered_merchants"]]
df.to_csv("pulse_up_districts.csv", index=False)
print("Rows:", len(df), "| Districts:", df.district_name_phonepe.nunique(),
      "| Quarters:", df.groupby(["year", "quarter"]).ngroups,
      "| Last quarter:", f"{df.year.iloc[-1]} Q{df.quarter.iloc[-1]}")
print("Blank merchant cells (expected, early 2018 only):", int(df.registered_merchants.isna().sum()))