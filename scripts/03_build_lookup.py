import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))  # all input and output files live in data/, so this runs from any folder
import re, pandas as pd, geopandas as gpd

pulse = pd.read_csv("pulse_up_districts.csv")
g = gpd.read_parquet("LGD_Districts.parquet")
up = g[g.state_lgd == 9][["dtname", "dist_lgd", "dtcode11"]].copy()

def norm(s):  # lower case, drop the word 'district', drop spaces and punctuation
    return re.sub(r"[^a-z]", "", s.lower().replace(" district", ""))
up["key"] = up.dtname.map(norm)

# Three names PhonePe spells differently from the boundary file (matched by hand)
manual = {"bagpat district": "Baghpat", "lakhimpur kheri district": "Kheri",
          "sant kabir nagar district": "Sant Kabeer Nagar"}

# LGD codes printed in a UP government document (epariyojana.up.gov.in, UP_68AB_NITI_Sep2025.pdf); covers 42 districts
up_govt_pdf = {"aligarh": 119, "ambedkar nagar": 121, "amethi": 640, "bahraich": 125, "ballia": 126, "balrampur": 127,
    "banda": 128, "barabanki": 129, "bareilly": 130, "basti": 131, "bijnor": 132, "budaun": 133, "chandauli": 135,
    "chitrakoot": 136, "deoria": 137, "etah": 138, "farrukhabad": 141, "fatehpur": 142, "ghazipur": 146, "gonda": 147,
    "gorakhpur": 148, "hardoi": 150, "jalaun": 151, "jaunpur": 152, "kasganj": 633, "kaushambi": 158,
    "lakhimpur kheri": 159, "kushinagar": 160, "lalitpur": 161, "mahoba": 165, "maharajganj": 164, "mirzapur": 170,
    "pilibhit": 173, "prayagraj": 120, "rampur": 176, "sambhal": 659, "shravasti": 181, "siddharthnagar": 182,
    "sitapur": 183, "sonbhadra": 184, "sant kabir nagar": 178, "bhadohi": 179}

rows = []
for n in sorted(pulse.district_name_phonepe.unique()):
    if n in manual:
        m = up[up.dtname == manual[n]]; how = "by hand (spelling differs)"
    else:
        m = up[up.key == norm(n)]; how = "automatic (same name once 'district' and spaces removed)"
    if len(m) != 1:
        rows.append({"district_name_phonepe": n, "match_method": "NO MATCH"}); continue
    r = m.iloc[0]; code = int(r.dist_lgd); short = n.replace(" district", "")
    check = ("matches" if up_govt_pdf[short] == code else "MISMATCH") if short in up_govt_pdf else "not in that document"
    rows.append({"district_name_phonepe": n, "district_name_boundary_file": r.dtname, "lgd_district_code": code,
                 "census2011_district_code": r.dtcode11, "lgd_state_code": 9, "match_method": how,
                 "check_vs_up_govt_document": check})

lk = pd.DataFrame(rows)
lk.to_csv("up_district_lookup.csv", index=False)
pulse.merge(lk[["district_name_phonepe", "lgd_district_code"]], on="district_name_phonepe", how="left") \
     .to_csv("pulse_up_districts_with_lgd.csv", index=False)

print("Matched:", lk.lgd_district_code.notna().sum(), "of", len(lk), "| Unique codes:", lk.lgd_district_code.nunique())
print(lk.match_method.value_counts().to_string())
print(lk.check_vs_up_govt_document.value_counts().to_string())