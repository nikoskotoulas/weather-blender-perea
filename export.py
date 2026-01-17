import json
from utils import daily_summary, to_athens

def export_json(df, path):
    j = df.reset_index()
    j["time"] = j["time"].astype(str)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(j.to_dict(orient="list"), f, ensure_ascii=False, indent=2)

def export_markdown(df, loc, path, snow_col):
    df2 = df.copy()
    df2.index = to_athens(df2.index)
    d = daily_summary(df2)
    
    lines = []
    lines.append(f"# Πρόγνωση για {loc}")
    lines.append("")
    lines.append("**Ενοποιημένη πρόγνωση ECMWF + ICON + GFS**")
    lines.append("")
    lines.append("## Ημερήσια σύνοψη")
    lines.append("")
    lines.append(d.round(1).to_markdown())
    lines.append("")

    # Snow messages
    hi = df2[df2[snow_col] >= 60]
    lo = df2[(df2[snow_col] >= 35) & (df2[snow_col] < 60)]
    lines.append("## Κύρια μηνύματα")
    if not hi.empty:
        lines.append(f"- ❄ Πιθανότητα χιονιού (SnowIndex ≥60) σε ώρες: {hi.index.min()} – {hi.index.max()}")
    if not lo.empty:
        lines.append(f"- 🌨️ Πιθανότητα χιονόνερου (SnowIndex 35–59).")
    if hi.empty and lo.empty:
        lines.append("- 🌨️ Χαμηλή πιθανότητα χιονιού.")
    lines.append("")
    
    lines.append("## Πρώτες 72 ώρες (ωριαία)")
    view = df2[["temperature_2m","temperature_850hPa","precipitation",
                "windspeed_10m","winddirection_10m",snow_col]]
    view.columns = ["T2m","T850","mm/h","Wind","Dir","SnowIndex"]
    lines.append(view.iloc[:72].round(2).to_markdown())

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
