import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="SMART ADMIN FLOW",
    page_icon="📊",
    layout="wide"
)

DATA_FILE = Path(__file__).parent / "SMART_ADMIN_FLOW_DATA.csv"

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)
    data["processing_hours"] = pd.to_numeric(data["processing_hours"], errors="coerce")
    for col in ["agency_name", "complaint_type", "borough", "descriptor"]:
        if col in data.columns:
            data[col] = data[col].fillna("Unknown").astype(str)
    return data

st.title("SMART ADMIN FLOW")
st.subheader("Analyse des délais de traitement des demandes de services publics")
st.caption("Projet TP3 — Sciences des Données | 3ème année Ingénieur d'État en Informatique | Groupe 02")

try:
    df = load_data()
except Exception as e:
    st.error(f"Impossible de charger le fichier de données : {e}")
    st.stop()

required = {"processing_hours", "agency_name", "complaint_type", "borough"}
missing = required - set(df.columns)
if missing:
    st.error("Colonnes manquantes dans le CSV : " + ", ".join(sorted(missing)))
    st.stop()

valid = df.dropna(subset=["processing_hours"]).copy()
valid = valid[valid["processing_hours"] >= 0].copy()

st.sidebar.header("Filtres interactifs")
agencies = sorted(valid["agency_name"].dropna().unique().tolist())
types = sorted(valid["complaint_type"].dropna().unique().tolist())
boroughs = sorted(valid["borough"].dropna().unique().tolist())

selected_agencies = st.sidebar.multiselect("Agence", agencies, default=agencies)
selected_types = st.sidebar.multiselect("Type de réclamation", types, default=types)
selected_boroughs = st.sidebar.multiselect("Borough", boroughs, default=boroughs)

max_hours = float(valid["processing_hours"].max()) if len(valid) else 0.0
duration_range = st.sidebar.slider(
    "Durée de traitement (heures)",
    min_value=0.0,
    max_value=max(1.0, max_hours),
    value=(0.0, max(1.0, max_hours)),
    step=0.5
)

filtered = valid[
    valid["agency_name"].isin(selected_agencies)
    & valid["complaint_type"].isin(selected_types)
    & valid["borough"].isin(selected_boroughs)
    & valid["processing_hours"].between(duration_range[0], duration_range[1])
].copy()

st.markdown("### Indicateurs clés")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Demandes affichées", f"{len(filtered):,}".replace(",", " "))
c2.metric("Durée moyenne", f"{filtered['processing_hours'].mean():.2f} h" if len(filtered) else "—")
c3.metric("Durée médiane", f"{filtered['processing_hours'].median():.2f} h" if len(filtered) else "—")
c4.metric("Durée maximale", f"{filtered['processing_hours'].max():.2f} h" if len(filtered) else "—")

if filtered.empty:
    st.warning("Aucune demande ne correspond aux filtres sélectionnés.")
    st.stop()

left, right = st.columns(2)

with left:
    st.markdown("### Types de réclamations les plus fréquents")
    top_types = filtered["complaint_type"].value_counts().head(10).rename_axis("Type").reset_index(name="Nombre")
    fig = px.bar(top_types, x="Nombre", y="Type", orientation="h",
                 title="Top 10 des types de réclamations")
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("### Demandes par agence")
    top_agencies = filtered["agency_name"].value_counts().head(10).rename_axis("Agence").reset_index(name="Nombre")
    fig = px.bar(top_agencies, x="Nombre", y="Agence", orientation="h",
                 title="Top 10 des agences")
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.markdown("### Distribution des durées")
    fig = px.histogram(filtered, x="processing_hours", nbins=35,
                       labels={"processing_hours": "Durée (heures)"},
                       title="Distribution des délais de traitement")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("### Durée selon le borough")
    fig = px.box(filtered, x="borough", y="processing_hours",
                 labels={"borough": "Borough", "processing_hours": "Durée (heures)"},
                 title="Comparaison des durées par borough")
    fig.update_layout(xaxis_tickangle=-25)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("### Tableau des données filtrées")
display_cols = [c for c in [
    "created_date", "closed_date", "agency", "agency_name",
    "complaint_type", "descriptor", "borough", "processing_hours"
] if c in filtered.columns]
st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

csv = filtered.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Télécharger les données filtrées (CSV)",
    data=csv,
    file_name="SMART_ADMIN_FLOW_filtered.csv",
    mime="text/csv"
)

st.caption("Source des données : NYC 311 Service Requests — jeu de données préparé dans Google Colab.")
