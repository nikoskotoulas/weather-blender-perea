import pandas as pd
from utils import utcnow, choose_weights

# Λίστα μεταβλητών που θα ενωθούν
VARS = [
    "temperature_2m","dewpoint_2m","precipitation",
    "snowfall","precipitation_probability","cloudcover",
    "windspeed_10m","winddirection_10m","temperature_850hPa"
]

def blend_all(cfg, df):
    start = utcnow()
    rows = []
    for ts, row in df.iterrows():
        lead_h = int((ts.tz_localize("UTC") - start).total_seconds() // 3600)
        rec = {"time": ts}
        for v in VARS:
            w = choose_weights(cfg, v, lead_h)
            num = 0.0
            den = 0.0
            for m, ww in w.items():
                col = f"{v}__{m}"
                if col in row and pd.notna(row[col]):
                    num += ww * float(row[col])
                    den += ww
            rec[v] = num/den if den > 0 else float("nan")
        rows.append(rec)
    return pd.DataFrame(rows).set_index("time").sort_index()
