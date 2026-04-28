import pandas as pd
import numpy as np

def engineer_features(meteo_df: pd.DataFrame) -> pd.DataFrame:
    df = meteo_df.copy()

    # GDD (Growing Degree Days) base 10°C
    df["gdd_jour"]   = (df["temp_moy_c"] - 10).clip(lower=0)
    df["gdd_cumule"] = df["gdd_jour"].cumsum().round(1)

    # Pluie glissante
    df["pluie_7j"]  = df["precipitation_mm"].rolling(7, min_periods=1).sum().round(1)
    df["pluie_14j"] = df["precipitation_mm"].rolling(14, min_periods=1).sum().round(1)

    # Bilan hydrique
    df["bilan_hydrique"] = (df["precipitation_mm"] - df["evapotranspiration"]).round(2)
    df["deficit_7j"]     = df["bilan_hydrique"].rolling(7, min_periods=1).sum().round(1)

    # Alerte irrigation
    df["alerte_irrigation"] = (df["pluie_7j"] < 5) | (df["deficit_7j"] < -15)

    return df

if __name__ == "__main__":
    from weather import fetch_meteo
    df = fetch_meteo(36.73, 9.18, "2024-03-01", "2024-05-31")
    df = engineer_features(df)
    print(df[["date","temp_moy_c","gdd_cumule","pluie_7j","deficit_7j","alerte_irrigation"]].head(10))
    print(f"\nJours alerte : {df['alerte_irrigation'].sum()}/{len(df)}")