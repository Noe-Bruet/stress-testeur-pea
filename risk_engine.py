"""Moteur de risque du Stress-Testeur PEA : uniquement des calculs, aucun affichage."""

import numpy as np
import pandas as pd
import yfinance as yf

JOURS_DE_BOURSE = 252
SCENARIOS = {
    "Krach Covid (fév.-mars 2020)": ("2020-02-19", "2020-03-18"),
    "Hausse des taux (janv.-sept. 2022)": ("2022-01-03", "2022-09-30"),
}


def telecharger_prix(tickers, debut):
    """Télécharge les cours de clôture ajustés et vérifie que chaque ticker a des données."""
    donnees = yf.download(tickers, start=debut, auto_adjust=True, progress=False)
    prix = donnees["Close"]
    tickers_manquants = []
    for ticker in tickers:
        if ticker not in prix.columns or prix[ticker].isna().all():
            tickers_manquants.append(ticker)
    if len(tickers_manquants) > 0:
        raise ValueError(f"Aucune donnée trouvée pour : {', '.join(tickers_manquants)}")
    return prix[tickers].dropna()


def calculer_rendements(prix):
    """Rendements simples quotidiens : P_t / P_(t-1) - 1."""
    return prix.pct_change().dropna()


def rendement_portefeuille(rendements, portefeuille):
    """Rendement quotidien du portefeuille à poids constants : somme des w_i * r_i."""
    poids = pd.Series(portefeuille)
    return (rendements * poids).sum(axis=1)


def volatilite_annualisee(rendements):
    """Écart-type des rendements quotidiens multiplié par racine de 252."""
    return rendements.std() * np.sqrt(JOURS_DE_BOURSE)


def serie_drawdown(rendements):
    """Perte depuis le plus haut historique, pour chaque date."""
    valeur = (1 + rendements).cumprod()
    plus_haut = valeur.cummax()
    return valeur / plus_haut - 1

def matrice_correlation(rendements):
    """Corrélation de chaque paire de titres, entre -1 et +1."""
    return rendements.corr()


def volatilite_par_covariance(rendements, portefeuille):
    """Volatilité annualisée du portefeuille par la formule racine de w' Σ w."""
    poids = pd.Series(portefeuille)
    covariance = rendements[poids.index].cov() * JOURS_DE_BOURSE
    variance = poids @ covariance @ poids
    return np.sqrt(variance)


def calculer_betas(rendements, rendements_marche):
    """Bêta de chaque colonne : Cov(titre, marché) / Var(marché)."""
    variance_marche = rendements_marche.var()
    betas = {}
    for colonne in rendements.columns:
        betas[colonne] = rendements[colonne].cov(rendements_marche) / variance_marche
    return pd.Series(betas)


def performance_periode(rendements, debut, fin):
    """Performance composée entre deux dates : sert aux stress tests historiques."""
    if rendements.index[0] > pd.Timestamp(debut):
        return float("nan")
    periode = rendements.loc[debut:fin]
    return (1 + periode).prod() - 1

def rendement_annualise(rendements):
    """CAGR : (1 + perf totale)^(1 / nb d'années) - 1, avec la durée réelle en années."""
    nb_annees = (rendements.index[-1] - rendements.index[0]).days / 365.25
    croissance = (1 + rendements).prod()
    return croissance ** (1 / nb_annees) - 1


def resume_portefeuille(rendements, portefeuille, rendements_marche):
    """Toutes les métriques clés d'un portefeuille, rassemblées dans un dictionnaire."""
    serie = rendement_portefeuille(rendements, portefeuille)
    return {
        "Performance totale": (1 + serie).prod() - 1,
        "Rendement annualisé": rendement_annualise(serie),
        "Volatilité annualisée": volatilite_par_covariance(rendements, portefeuille),
        "Drawdown maximal": serie_drawdown(serie).min(),
        "Bêta vs indice": serie.cov(rendements_marche) / rendements_marche.var(),
    }


def stress_tests(serie_portefeuille, rendements_marche):
    """Performance du portefeuille et de l'indice sur chaque scénario de crise."""
    resultats = []
    for nom, (debut, fin) in SCENARIOS.items():
        resultats.append({
            "Scénario": nom,
            "Portefeuille": performance_periode(serie_portefeuille, debut, fin),
            "Indice": performance_periode(rendements_marche, debut, fin),
        })
    return pd.DataFrame(resultats)