import pandas as pd
import numpy as np
from datetime import datetime, timezone

def utcnow():
    return pd.Timestamp(datetime.now(timezone.utc))

def to_athens(idx):
    if idx.tz is None:
        return idx.tz_localize("UTC").tz_convert("Europe/Athens")
    return idx.tz_convert("Europe/Athens")

def choose_weights(cfg, var, lead_h):
    b = cfg["blending"]
    def get_segment(seg):
        return b.get(var, {}).get(seg, b.get(var, {}).get("all", {"ecmwf":0.5,"icon":0.3,"gfs":0.2}))
    if lead_h <= 48:
        return get_segment("h0_48")
    if lead_h <= 120:
        return get_segment("h48_120")
    if lead_h <= 72:
        return get_segment("h0_72")
    return get_segment("h120p") if "h120p" in b.get(var, {}) else get_segment("all")

def daily_summary(df):
    return pd.DataFrame({
        "Tmax(°C)": df["temperature_2m"].resample("D").max(),
        "Tmin(°C)": df["temperature_2m"].resample("D").min(),
        "Rain(mm)": df["precipitation"].resample("D").sum(),
        "WindMax(m/s)": df["windspeed_10m"].resample("D").max()
    })
