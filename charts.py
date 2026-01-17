import matplotlib.pyplot as plt
import pandas as pd
from utils import to_athens

def plot_timeseries(df, loc, path):
    df2 = df.copy()
    df2.index = to_athens(df2.index)
    
    plt.figure(figsize=(10,5))
    plt.plot(df2.index, df2["temperature_2m"], label="T2m (°C)")
    plt.plot(df2.index, df2["temperature_850hPa"], label="T850 (°C)")
    plt.bar(df2.index, df2["precipitation"], color="blue", alpha=0.3, label="Precip (mm/h)")
    plt.legend()
    plt.title(f"Πρόγνωση καιρού - {loc}")
    plt.xlabel("Ώρα")
    plt.ylabel("T (°C) / Precip (mm/h)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
