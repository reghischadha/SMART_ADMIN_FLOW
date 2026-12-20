import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="SMART ADMIN FLOW", page_icon="📊", layout="wide")
DATA_FILE = Path(__file__).parent / "SMART_ADMIN_FLOW_DATA.csv"

st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#0b1428 0%,#142544 55%,#102e45 100%);color:#f4f7fc}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#132542,#0d1a30);border-right:1px solid #28516c}
[data-testid="stSidebar"] *{color:#f4f7fc!important}
h1,h2,h3{color:#f4f7fc!important}
p,label{color:#c5d2e5}
.hero{background:linear-gradient(110deg,#1d3a63,#176477);border:1px solid #397e91;border-radius:18px;padding:24px 28px;margin-bottom:22px;box-shadow:0 10px 28px #0005}
.hero h1{margin:0;font-size:2.1rem}.hero p{margin:7px 0 0;color:#dceaf7}
div[data-testid="stMetric"]{background:linear-gradient(145deg,#20395f,#192e4e);border:1px solid #397e91;padding:16px;border-radius:15px;box-shadow:0 7px 18px #0004}
div[data-testid="stMetricLabel"]{color:#bbd0e8!important}div[data-testid="stMetricValue"]{color:white!important}
div[data-testid="stSelectbox"]>label,div[data-testid="stSlider"]>label{color:#eaf2fc!important;font-weight:600}
.stSelectbox div[data-baseweb="select"]>div{background:#20395f;border-color:#42658e;color:white;border-radius:9px}
.stButton>button,.stDownloadButton>button{background:linear-gradient(90deg,#25afc2,#397de0);color:white;border:0;border-radius:10px;font-weight:700}
.block-container{padding-top:1.6rem;padding-bottom:2rem}
hr{border-color:#385779}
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

template = "plotly_dark"
transparent = "rgba(0,0,0,0)"
palette = ["#39C6D8","#5687F5","#F2B84B","#7BD6A7","#B58AF5","#F28C8C","#65B8E8"]

left,right = st.columns(2)
with left:
    st.markdown("### 📚 Types de réclamations les plus fréquents")
    d = filtered.complaint_type.value_counts().head(10).rename_axis("Type").reset_index(name="Nombre")
    fig = px.bar(d,x="Nombre",y="Type",orientation="h",color="Nombre",
                 color_continuous_scale=["#245a83","#39c6d8"],template=template,
                 title="Top 10 des types de réclamations")
    fig.update_layout(yaxis={"categoryorder":"total ascending"},paper_bgcolor=transparent,
                      plot_bgcolor=transparent,font_color="#eaf2fc",coloraxis_showscale=False)
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.markdown("### 🏢 Demandes par agence")
    d = filtered.agency_name.value_counts().head(10).rename_axis("Agence").reset_index(name="Nombre")
    fig = px.bar(d,x="Nombre",y="Agence",orientation="h",color="Nombre",
                 color_continuous_scale=["#284b86","#f2b84b"],template=template,
                 title="Top 10 des agences")
    fig.update_layout(yaxis={"categoryorder":"total ascending"},paper_bgcolor=transparent,
                      plot_bgcolor=transparent,font_color="#eaf2fc",coloraxis_showscale=False)
    st.plotly_chart(fig,use_container_width=True)

left,right = st.columns(2)
with left:
    st.markdown("### ⏱️ Distribution des durées")
    fig = px.histogram(filtered,x="processing_hours",nbins=35,
                       labels={"processing_hours":"Durée (heures)"},
                       title="Distribution des délais de traitement",
                       template=template,color_discrete_sequence=["#39C6D8"])
    fig.update_layout(paper_bgcolor=transparent,plot_bgcolor=transparent,font_color="#eaf2fc")
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.markdown("### 🗺️ Durée selon le borough")
    fig = px.box(filtered,x="borough",y="processing_hours",
                 labels={"borough":"Borough","processing_hours":"Durée (heures)"},
                 title="Comparaison des durées par borough",template=template,
                 color="borough",color_discrete_sequence=palette)
    fig.update_layout(paper_bgcolor=transparent,plot_bgcolor=transparent,font_color="#eaf2fc",
                      showlegend=False,xaxis_tickangle=-20)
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

