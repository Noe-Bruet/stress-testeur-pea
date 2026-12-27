from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

import risk_engine

st.set_page_config(page_title="Stress-Testeur PEA", layout="wide")
st.title("Stress-Testeur & Analyseur de Risque PEA")
st.caption(
    "Outil pédagogique d'analyse de risque. Il décrit des données passées "
    "et ne constitue en aucun cas un conseil en investissement."
)

indice = "^FCHI"


@st.cache_data(ttl="12h")
def charger_donnees(tickers, indice, debut):
    prix = risk_engine.telecharger_prix(tickers + [indice], debut)
    rendements = risk_engine.calculer_rendements(prix)
    return rendements[tickers], rendements[indice]


def lire_portefeuille(tableau):
    """Transforme le tableau saisi en dictionnaire {ticker: poids entre 0 et 1}."""
    portefeuille = {}
    for _, ligne in tableau.iterrows():
        if pd.isna(ligne["Ticker"]) or pd.isna(ligne["Poids (%)"]):
            continue
        ticker = str(ligne["Ticker"]).strip().upper()
        poids = ligne["Poids (%)"] / 100
        if ticker == "" or poids == 0:
            continue
        portefeuille[ticker] = portefeuille.get(ticker, 0) + poids
    return portefeuille


def formater_valeur(nom, valeur):
    if nom == "Bêta vs indice":
        return f"{valeur:.2f}"
    return f"{valeur:.2%}"


def formater_ecart(nom, ecart):
    if nom == "Bêta vs indice":
        return f"{ecart:+.2f}"
    return f"{ecart * 100:+.2f} pts"


# ---------------------------------------------------------------------------
# Barre latérale : saisie du portefeuille
# ---------------------------------------------------------------------------
st.sidebar.header("Ton portefeuille")
st.sidebar.caption("Saisis tes lignes (tickers Yahoo Finance) et leurs poids. Le total doit faire 100 %.")

portefeuille_exemple = pd.DataFrame({
    "Ticker": ["CW8.PA", "MC.PA", "AI.PA", "OR.PA"],
    "Poids (%)": [50, 20, 15, 15],
})
tableau_saisi = st.sidebar.data_editor(
    portefeuille_exemple,
    num_rows="dynamic",
    hide_index=True,
    column_config={
        "Ticker": st.column_config.TextColumn("Ticker"),
        "Poids (%)": st.column_config.NumberColumn("Poids (%)", min_value=0, max_value=100, step=1),
    },
)

date_debut = st.sidebar.date_input(
    "Début de l'analyse",
    value=date(2020, 1, 1),
    min_value=date(2005, 1, 1),
    max_value=date.today(),
    format="DD/MM/YYYY",
)

portefeuille = lire_portefeuille(tableau_saisi)
total_initial = sum(portefeuille.values())

if len(portefeuille) == 0:
    st.info("Saisis au moins une ligne dans le tableau de gauche pour lancer l'analyse.")
    st.stop()

if abs(total_initial - 1) > 0.0001:
    st.error(
        f"Les poids de ton portefeuille totalisent {total_initial:.0%}. "
        "Ajuste-les dans le tableau de gauche pour qu'ils fassent 100 %."
    )
    st.stop()

# ---------------------------------------------------------------------------
# Barre latérale : ajout d'une ligne pour le What-If
# ---------------------------------------------------------------------------
st.sidebar.divider()
st.sidebar.header("Mode What-If")
st.sidebar.caption(
    "Modifie les poids pour simuler une autre allocation. "
    "Mettre une ligne à 0 % revient à la retirer."
)

nouveau_ticker = st.sidebar.text_input(
    "Ajouter une ligne (ticker Yahoo Finance)",
    placeholder="ex. SU.PA",
).strip().upper()

tickers = list(portefeuille.keys())
tickers_simulation = list(tickers)
if nouveau_ticker != "" and nouveau_ticker not in tickers_simulation:
    tickers_simulation.append(nouveau_ticker)

# ---------------------------------------------------------------------------
# Chargement des données, avec gestion des erreurs
# ---------------------------------------------------------------------------
try:
    rendements, rendements_marche = charger_donnees(tickers_simulation, indice, date_debut)
except ValueError as erreur:
    st.error(f"{erreur}. Vérifie l'orthographe du ticker sur Yahoo Finance (ex. SU.PA pour Schneider Electric).")
    st.stop()

st.caption(
    f"Période analysée : du {rendements.index[0]:%d/%m/%Y} au {rendements.index[-1]:%d/%m/%Y} "
    f"({len(rendements)} séances)."
)

serie_ptf = risk_engine.rendement_portefeuille(rendements, portefeuille)
resume = risk_engine.resume_portefeuille(rendements, portefeuille, rendements_marche)

# ---------------------------------------------------------------------------
# Analyse du portefeuille actuel
# ---------------------------------------------------------------------------
st.subheader("Indicateurs de risque")
colonnes = st.columns(5)
for colonne, nom in zip(colonnes, resume):
    colonne.metric(nom, formater_valeur(nom, resume[nom]))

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
        tableau.style.format({"Portefeuille": "{:.2%}", "Indice": "{:.2%}"}, na_rep="Hors période"),
        hide_index=True,
    )

# ---------------------------------------------------------------------------
# Barre latérale : curseurs du What-If
# ---------------------------------------------------------------------------
nouveau_portefeuille = {}
for ticker in tickers_simulation:
    poids_pct = st.sidebar.slider(
        ticker,
        min_value=0,
        max_value=100,
        value=round(portefeuille.get(ticker, 0) * 100),
        step=1,
        format="%d %%",
    )
    nouveau_portefeuille[ticker] = poids_pct / 100

total = sum(nouveau_portefeuille.values())
st.sidebar.metric("Total des poids simulés", f"{total:.0%}")

# ---------------------------------------------------------------------------
# Simulation What-If
# ---------------------------------------------------------------------------
st.divider()
st.header("Simulation What-If : avant / après")

if abs(total - 1) > 0.0001:
    st.warning("Le total des poids simulés doit être égal à 100 % pour lancer la simulation.")
else:
    resume_apres = risk_engine.resume_portefeuille(rendements, nouveau_portefeuille, rendements_marche)
    serie_apres = risk_engine.rendement_portefeuille(rendements, nouveau_portefeuille)

    st.caption(
        "Grand chiffre : valeur du portefeuille simulé. "
        "Petit chiffre : écart par rapport au portefeuille actuel."
    )
    colonnes = st.columns(5)
    for colonne, nom in zip(colonnes, resume):
        ecart = resume_apres[nom] - resume[nom]
        colonne.metric(
            nom,
            formater_valeur(nom, resume_apres[nom]),
            delta=formater_ecart(nom, ecart),
            delta_color="off",
        )

    comparaison = pd.DataFrame({
        "Portefeuille actuel": 100 * (1 + serie_ptf).cumprod(),
        "Portefeuille simulé": 100 * (1 + serie_apres).cumprod(),
    })
    st.plotly_chart(px.line(
        comparaison,
        title="Performance base 100 : actuel vs simulé",
        color_discrete_sequence=["#9aa0a6", "#4c8bf5"],
    ))

    stress_avant = risk_engine.stress_tests(serie_ptf, rendements_marche)
    stress_apres = risk_engine.stress_tests(serie_apres, rendements_marche)
    tableau_stress = pd.DataFrame({
        "Scénario": stress_avant["Scénario"],
        "Actuel": stress_avant["Portefeuille"],
        "Simulé": stress_apres["Portefeuille"],
        "Indice": stress_avant["Indice"],
    })
    st.subheader("Stress tests : actuel vs simulé")
    st.dataframe(
        tableau_stress.style.format(
            {"Actuel": "{:.2%}", "Simulé": "{:.2%}", "Indice": "{:.2%}"},
            na_rep="Hors période",
        ),
        hide_index=True,
    )