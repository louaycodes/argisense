import folium
import numpy as np

def generate_ndvi_map(lat=36.73, lon=9.18) -> folium.Map:
    m = folium.Map(location=[lat, lon], zoom_start=11,
                   tiles="CartoDB positron")

    # Zones simulées autour de Béja avec NDVI réaliste
    zones = [
        {"nom": "Parcelle A — Blé",     "lat": 36.74, "lon": 9.16, "ndvi": 0.65},
        {"nom": "Parcelle B — Blé",     "lat": 36.72, "lon": 9.20, "ndvi": 0.48},
        {"nom": "Parcelle C — Orge",    "lat": 36.75, "lon": 9.22, "ndvi": 0.31},
        {"nom": "Parcelle D — Jachère", "lat": 36.71, "lon": 9.15, "ndvi": 0.18},
        {"nom": "Parcelle E — Blé",     "lat": 36.73, "lon": 9.25, "ndvi": 0.72},
    ]

    def ndvi_color(ndvi):
        if ndvi >= 0.6:  return "#1b5e20"
        if ndvi >= 0.45: return "#639922"
        if ndvi >= 0.3:  return "#f9a825"
        return "#b71c1c"

    def ndvi_status(ndvi):
        if ndvi >= 0.6:  return "Saine"
        if ndvi >= 0.45: return "Normale"
        if ndvi >= 0.3:  return "Stress léger"
        return "Stress sévère"

    for z in zones:
        color = ndvi_color(z["ndvi"])
        folium.CircleMarker(
            location=[z["lat"], z["lon"]],
            radius=30,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            popup=folium.Popup(
                f"<b>{z['nom']}</b><br>"
                f"NDVI : {z['ndvi']}<br>"
                f"État : {ndvi_status(z['ndvi'])}",
                max_width=200
            ),
            tooltip=f"{z['nom']} — NDVI {z['ndvi']}"
        ).add_to(m)

    return m