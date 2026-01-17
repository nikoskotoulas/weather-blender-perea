def fetch_model_series(model_key, base_url, lat, lon, hours, vars, tz):
    import requests
    import pandas as pd

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(vars),
        "forecast_days": 7,
        "timezone": tz,
    }
    r = requests.get(base_url, params=params, timeout=60)
    r.raise_for_status()
    js = r.json()
    df = pd.DataFrame(js["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    df.set_index("time", inplace=True)
    df.columns = [f"{c}__{model_key}" for c in df.columns]
    return df
