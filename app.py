import plotly.express as px
import streamlit as st

import risk_engine

st.set_page_config(page_title="Stress-Testeur PEA", layout="wide")
st.title("Stress-Testeur & Analyseur de Risque PEA")
st.caption(
    "Outil pédagogique d'analyse de risque. Il décrit des données passées "
    "et ne constitue en aucun cas un conseil en investissement."
)

portefeuille = {"CW8.PA": 0.50, "MC.PA": 0.20, "AI.PA": 0.15, "OR.PA": 0.15}
indice = "^FCHI"
date_debut = "2020-01-01"


@st.cache_data
def charger_donnees(tickers, indice, debut):
    prix = risk_engine.telecharger_prix(tickers + [indice], debut)
    rendements = risk_engine.calculer_rendements(prix)
    return rendements[tickers], rendements[indice]


tickers = list(portefeuille.keys())
rendements, rendements_marche = charger_donnees(tickers, indice, date_debut)
serie_ptf = risk_engine.rendement_portefeuille(rendements, portefeuille)
resume = risk_engine.resume_portefeuille(rendements, portefeuille, rendements_marche)

st.subheader("Indicateurs de risque")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Performance totale", f"{resume['Performance totale']:.2%}")
c2.metric("Rendement annualisé", f"{resume['Rendement annualisé']:.2%}")
c3.metric("Volatilité annualisée", f"{resume['Volatilité annualisée']:.2%}")
c4.metric("Drawdown maximal", f"{resume['Drawdown maximal']:.2%}")
c5.metric("Bêta vs CAC 40", f"{resume['Bêta vs indice']:.2f}")

st.subheader("Performance base 100")
base100 = 100 * (1 + rendements).cumprod()
base100["Portefeuille"] = 100 * (1 + serie_ptf).cumprod()
st.plotly_chart(px.line(base100))

gauche, droite = st.columns(2)

with gauche:
    st.subheader("Corrélations")
    correlation = risk_engine.matrice_correlation(rendements)
    fig = px.imshow(correlation, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
    st.plotly_chart(fig)

with droite:
    st.subheader("Stress tests historiques")
    tableau = risk_engine.stress_tests(serie_ptf, rendements_marche)
    st.dataframe(
        tableau.style.format({"Portefeuille": "{:.2%}", "Indice": "{:.2%}"}),
        hide_index=True,
    )