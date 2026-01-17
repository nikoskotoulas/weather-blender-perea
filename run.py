import os
import pandas as pd
from fetch_models import fetch_model_series
from blend import blend_all
from export import export_json, export_markdown
from charts import plot_timeseries
import yaml

# Φάκελος output
OUTPUT_DIR = "../output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Διαβάζουμε config
with open("config.yaml", "r", encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

loc = cfg["location"]["name"]
lat = cfg["location"]["lat"]
lon = cfg["location"]["lon"]
tz = cfg["location"]["tz"]

# Μεταβλητές που θα κατεβάσουμε
vars_ = cfg["forecast"]["hourly_vars"]

print(f"Κατέβασμα δεδομένων για {loc}")

# Κατέβασμα ECMWF / ICON / GFS
dfs = []
for model in ["ecmwf", "icon", "gfs"]:
    base = cfg["forecast"]["models"][model]["base"]
    df = fetch_model_series(model, base, lat, lon, 24*cfg["forecast"]["days"], vars_, tz)
    dfs.append(df)

# Συνένωση όλων των μοντέλων σε ένα dataframe
df_all = pd.concat(dfs, axis=1)

# Blending
df_blend = blend_all(cfg, df_all)

# Υπολογισμός Snow Index (απλό παράδειγμα)
# Σου δίνει 0-100 πιθανότητα χιονιού/χιονόνερου
def compute_snow_index(row, cfg):
    score = 0
    snow_cfg = cfg["forecast"].get("snow_signal", {})
    # Βασισμένο σε t2m
    t2m = row.get("temperature_2m", 999)
    for k,v in snow_cfg.get("t2m", {}).items():
        if t2m <= float(k.replace("le_","")):
            score += v
    # Προσθήκη βασισμένη σε t850
    t850 = row.get("temperature_850hPa", 999)
    for k,v in snow_cfg.get("t850", {}).items():
        if t850 <= float(k.replace("le_","")):
            score += v
    # Προσθήκη βασισμένη σε precipitation
    precip = row.get("precipitation", 0)
    for k,v in snow_cfg.get("precip", {}).items():
        if precip >= float(k.replace("ge_","").replace("_",".")):
            score += v
    return min(score, 100)

df_blend["SnowIndex"] = df_blend.apply(lambda r: compute_snow_index(r, cfg), axis=1)

# Εξαγωγή JSON + Markdown
json_path = os.path.join(OUTPUT_DIR, "forecast.json")
md_path = os.path.join(OUTPUT_DIR, "forecast.md")

export_json(df_blend, json_path)
export_markdown(df_blend, loc, md_path, "SnowIndex")

# Charts
png_path = os.path.join(OUTPUT_DIR, "forecast.png")
plot_timeseries(df_blend, loc, png_path)

print("✅ Όλα τα αρχεία δημιουργήθηκαν στο φάκελο output:")
print("  JSON:", json_path)
print("  Markdown:", md_path)
print("  Chart:", png_path)
