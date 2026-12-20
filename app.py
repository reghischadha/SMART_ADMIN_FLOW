import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="SMART ADMIN FLOW", page_icon="📊", layout="wide")
DATA_FILE = Path(__file__).parent / "SMART_ADMIN_FLOW_DATA.csv"

st.markdown("""
<style>
:root {
  --ink: #263746;
  --muted: #667784;
  --accent: #278C86;
  --accent-dark: #216F6B;
  --line: #DCE4E7;
  --surface: #FFFFFF;
  --canvas: #F3F6F5;
}
.stApp {
  background: #F3F6F5;
  color: var(--ink);
}
[data-testid="stHeader"] { background: rgba(243,246,245,.92); }
[data-testid="stSidebar"] {
  background: #E9EFED;
  border-right: 1px solid #D6E0DC;
}
[data-testid="stSidebar"] * { color: #2D4148 !important; }
h1, h2, h3, h4 { color: #263746 !important; }
p, label, .stCaption { color: #64747D; }
.hero {
  background: linear-gradient(110deg, #FFFFFF 0%, #E8F1EF 100%);
  border: 1px solid #D6E3DF;
  border-left: 6px solid #278C86;
  border-radius: 15px;
  padding: 24px 28px;
  margin-bottom: 22px;
  box-shadow: 0 5px 18px rgba(34,61,59,.06);
}
.hero h1 { margin: 0; color: #243B43 !important; font-size: 2.05rem; letter-spacing: .2px; }
.hero p { margin: 7px 0 0; color: #61747A; }
div[data-testid="stMetric"] {
  background: #FFFFFF;
  border: 1px solid #DCE5E2;
  border-top: 3px solid #278C86;
  padding: 16px 18px;
  border-radius: 13px;
  box-shadow: 0 4px 14px rgba(35,62,58,.05);
}
div[data-testid="stMetricLabel"] { color: #667780 !important; }
div[data-testid="stMetricValue"] { color: #263D46 !important; }
div[data-testid="stMetricDelta"] { color: #278C86 !important; }
div[data-testid="stSelectbox"] > label,
div[data-testid="stSlider"] > label { color: #344B52 !important; font-weight: 650; }
.stSelectbox div[data-baseweb="select"] > div {
  background: #FFFFFF;
  border: 1px solid #CBD8D5;
  color: #263D46;
  border-radius: 8px;
}
.stButton > button, .stDownloadButton > button {
  background: #278C86;
  color: #FFFFFF;
  border: 1px solid #278C86;
  border-radius: 9px;
  font-weight: 650;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  background: #216F6B;
  border-color: #216F6B;
  color: #FFFFFF;
}
.block-container { padding-top: 1.55rem; padding-bottom: 2rem; }
hr { border-color: #DCE4E1; }
[data-testid="stDataFrame"] { border: 1px solid #DCE5E2; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)
    data["processing_hours"] = pd.to_numeric(data["processing_hours"], errors="coerce")
    for col in ["agency_name", "complaint_type", "borough", "descriptor"]:
        if col in data.columns:
            data[col] = data[col].fillna("Unknown").astype(str)
    return data

st.markdown("""
<div class="hero">
<h1>📊 SMART ADMIN FLOW</h1>
<p>Analyse intelligente des délais de traitement des demandes de services publics</p>
<p>TP3 · Sciences des Données · 3ème année Ingénieur d'État en Informatique · Groupe 02</p>
</div>""", unsafe_allow_html=True)

try:
    df = load_data()
except Exception as e:
    st.error(f"Impossible de charger le fichier de données : {e}")
    st.info("Vérifiez que SMART_ADMIN_FLOW_DATA.csv est dans le même dépôt GitHub que app.py.")
    st.stop()

required = {"processing_hours", "agency_name", "complaint_type", "borough"}
missing = required - set(df.columns)
if missing:
    st.error("Colonnes manquantes dans le CSV : " + ", ".join(sorted(missing)))
    st.stop()

valid = df.dropna(subset=["processing_hours"]).copy()
valid = valid[valid["processing_hours"] >= 0].copy()

st.sidebar.markdown("## 🎛️ Filtres interactifs")
st.sidebar.caption("Choisissez une seule valeur ou laissez « Toutes » pour afficher toutes les données.")

def choices(series, all_text):
    return [all_text] + sorted(series.dropna().astype(str).unique().tolist())

all_agencies, all_types, all_boroughs = "Toutes les agences", "Tous les types", "Tous les boroughs"
agency = st.sidebar.selectbox("1 · Agence", choices(valid["agency_name"], all_agencies))
ctype = st.sidebar.selectbox("2 · Type de réclamation", choices(valid["complaint_type"], all_types))
borough = st.sidebar.selectbox("3 · Borough", choices(valid["borough"], all_boroughs))
max_hours = float(valid["processing_hours"].max()) if not valid.empty else 1.0
duration = st.sidebar.slider("4 · Durée de traitement (heures)", 0.0, max(1.0, max_hours),
                             (0.0, max(1.0, max_hours)), step=0.5)
st.sidebar.markdown("---")
st.sidebar.caption("Les chiffres et graphiques se mettent à jour automatiquement.")

filtered = valid.copy()
if agency != all_agencies:
    filtered = filtered[filtered["agency_name"] == agency]
if ctype != all_types:
    filtered = filtered[filtered["complaint_type"] == ctype]
if borough != all_boroughs:
    filtered = filtered[filtered["borough"] == borough]
filtered = filtered[filtered["processing_hours"].between(duration[0], duration[1])].copy()

st.markdown("### 📌 Indicateurs clés")
c1,c2,c3,c4 = st.columns(4)
c1.metric("Demandes affichées", f"{len(filtered):,}".replace(",", " "))
c2.metric("Durée moyenne", f"{filtered.processing_hours.mean():.2f} h" if len(filtered) else "—")
c3.metric("Durée médiane", f"{filtered.processing_hours.median():.2f} h" if len(filtered) else "—")
c4.metric("Durée maximale", f"{filtered.processing_hours.max():.2f} h" if len(filtered) else "—")
if filtered.empty:
    st.warning("Aucune demande ne correspond aux filtres. Choisissez « Toutes » ou élargissez la durée.")
    st.stop()

template = "plotly_white"
transparent = "#FFFFFF"
palette = ["#39C6D8","#5687F5","#F2B84B","#7BD6A7","#B58AF5","#F28C8C","#65B8E8"]

left,right = st.columns(2)
with left:
    st.markdown("### 📚 Types de réclamations les plus fréquents")
    d = filtered.complaint_type.value_counts().head(10).rename_axis("Type").reset_index(name="Nombre")
    fig = px.bar(d,x="Nombre",y="Type",orientation="h",color="Nombre",
                 color_continuous_scale=["#B9DCD6","#278C86"],template=template,
                 title="Top 10 des types de réclamations")
    fig.update_layout(yaxis={"categoryorder":"total ascending"},paper_bgcolor=transparent,
                      plot_bgcolor=transparent,font_color="#344B52",coloraxis_showscale=False,
                      xaxis=dict(showgrid=True, gridcolor="#E7ECEA"))
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.markdown("### 🏢 Demandes par agence")
    d = filtered.agency_name.value_counts().head(10).rename_axis("Agence").reset_index(name="Nombre")
    fig = px.bar(d,x="Nombre",y="Agence",orientation="h",color="Nombre",
                 color_continuous_scale=["#D5E6E1","#C28B43"],template=template,
                 title="Top 10 des agences")
    fig.update_layout(yaxis={"categoryorder":"total ascending"},paper_bgcolor=transparent,
                      plot_bgcolor=transparent,font_color="#344B52",coloraxis_showscale=False,
                      xaxis=dict(showgrid=True, gridcolor="#E7ECEA"))
    st.plotly_chart(fig,use_container_width=True)

left,right = st.columns(2)
with left:
    st.markdown("### ⏱️ Distribution des durées")
    fig = px.histogram(filtered,x="processing_hours",nbins=35,
                       labels={"processing_hours":"Durée (heures)"},
                       title="Distribution des délais de traitement",
                       template=template,color_discrete_sequence=["#278C86"])
    fig.update_layout(paper_bgcolor=transparent,plot_bgcolor=transparent,font_color="#344B52", xaxis=dict(showgrid=True, gridcolor="#E7ECEA"), yaxis=dict(showgrid=True, gridcolor="#E7ECEA"))
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.markdown("### 🗺️ Durée selon le borough")
    fig = px.box(filtered,x="borough",y="processing_hours",
                 labels={"borough":"Borough","processing_hours":"Durée (heures)"},
                 title="Comparaison des durées par borough",template=template,
                 color="borough",color_discrete_sequence=["#278C86","#C28B43","#6E8F9B","#91B7A8","#A88D70","#7897B8","#B7A7C9"])
    fig.update_layout(paper_bgcolor=transparent,plot_bgcolor=transparent,font_color="#344B52",
                      showlegend=False,xaxis_tickangle=-20, xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#E7ECEA"))
    st.plotly_chart(fig,use_container_width=True)

st.markdown("---")
st.markdown("### 🧾 Tableau des données filtrées")
cols = [c for c in ["created_date","closed_date","agency","agency_name","complaint_type",
                    "descriptor","borough","processing_hours"] if c in filtered.columns]
st.dataframe(filtered[cols],use_container_width=True,hide_index=True)
csv = filtered.to_csv(index=False).encode("utf-8-sig")
st.download_button("⬇️ Télécharger les données filtrées (CSV)",data=csv,
                   file_name="SMART_ADMIN_FLOW_filtered.csv",mime="text/csv")
st.markdown("---")
st.caption("Source : NYC 311 Service Requests · Données préparées et nettoyées dans Google Colab.")


