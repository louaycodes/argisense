import pandas as pd

def generate_alerts(df: pd.DataFrame) -> list:
    alerts = []
    last = df.iloc[-1]

    if last["deficit_7j"] < -15:
        alerts.append({
            "niveau": "critique",
            "message": f"Déficit hydrique sévère : {last['deficit_7j']:.1f} mm/7j — Irriguer dans les 24h",
        })
    elif last["pluie_7j"] < 5:
        alerts.append({
            "niveau": "attention",
            "message": f"Pluie insuffisante : {last['pluie_7j']:.1f} mm/7j — Surveiller l'humidité sol",
        })

    if last["temp_moy_c"] > 28:
        alerts.append({
            "niveau": "attention",
            "message": f"Chaleur excessive : {last['temp_moy_c']:.1f}°C — Risque stress thermique",
        })

    if not alerts:
        alerts.append({
            "niveau": "ok",
            "message": "Conditions favorables — Aucune action requise",
        })

    return alerts

if __name__ == "__main__":
    import sys
    sys.path.append("modules")
    from weather import fetch_meteo
    from fusion import engineer_features

    df = fetch_meteo(36.73, 9.18, "2024-03-01", "2024-05-31")
    df = engineer_features(df)
    alerts = generate_alerts(df)
    for a in alerts:
        print(f"[{a['niveau'].upper()}] {a['message']}")