import streamlit as st
import sys
sys.path.append("modules")

from weather import fetch_meteo
from fusion import engineer_features
from model import generate_demo_data, train_model
from alerts import generate_alerts
import plotly.express as px
from streamlit_folium import st_folium
from modules.ndvi import generate_ndvi_map

st.set_page_config(page_title="AgriSense", page_icon="🌾", layout="wide")
st.title("🌾 AgriSense — Tableau de bord intelligent")
st.caption("Zone : Béja, Tunisie — Culture : Blé")

with st.spinner("Chargement des données météo..."):
    df = fetch_meteo(36.73, 9.18, "2024-03-01", "2024-05-31")
    df = engineer_features(df)
    df = generate_demo_data(df)

# ── Métriques clés ────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("Temp. moy. actuelle", f"{df['temp_moy_c'].iloc[-1]:.1f} °C")
col2.metric("Pluie 7 derniers jours", f"{df['pluie_7j'].iloc[-1]:.1f} mm")
col3.metric("Bilan hydrique 7j", f"{df['deficit_7j'].iloc[-1]:.1f} mm")
col4.metric("GDD cumulé", f"{df['gdd_cumule'].iloc[-1]:.0f}")

st.divider()

st.subheader("Carte NDVI — Parcelles Béja")
ndvi_map = generate_ndvi_map()
st_folium(ndvi_map, width=700, height=400)

st.divider()

# ── Alertes ───────────────────────────────────────────────────────
st.subheader("Alertes")
alerts = generate_alerts(df)
for a in alerts:
    if a["niveau"] == "critique":
        st.error(f"🔴 {a['message']}")
    elif a["niveau"] == "attention":
        st.warning(f"🟡 {a['message']}")
    else:
        st.success(f"🟢 {a['message']}")

st.divider()

# ── Graphiques ────────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Température & Pluie")
    fig = px.bar(df, x="date", y="precipitation_mm", color_discrete_sequence=["#378ADD"])
    fig.add_scatter(x=df["date"], y=df["temp_moy_c"], name="Temp moy °C", yaxis="y2")
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    st.subheader("GDD cumulé")
    fig2 = px.line(df, x="date", y="gdd_cumule", color_discrete_sequence=["#639922"])
    st.plotly_chart(fig2, use_container_width=True)

# ── Prédiction rendement ──────────────────────────────────────────
st.subheader("Prédiction rendement")
model = train_model(df)
features = ["temp_moy_c","pluie_7j","pluie_14j","gdd_cumule","deficit_7j","bilan_hydrique"]
pred = model.predict(df[features].fillna(0))
df["rendement_predit"] = pred
fig3 = px.line(df, x="date", y=["rendement_tha","rendement_predit"],
               color_discrete_sequence=["#639922","#D85A30"])
st.plotly_chart(fig3, use_container_width=True)