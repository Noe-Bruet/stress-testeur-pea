"""Moteur de risque du Stress-Testeur PEA : uniquement des calculs, aucun affichage."""

import numpy as np
import pandas as pd
import yfinance as yf

JOURS_DE_BOURSE = 252


def telecharger_prix(tickers, debut):
    """Télécharge les cours de clôture ajustés et garde les dates communes."""
    donnees = yf.download(tickers, start=debut, auto_adjust=True, progress=False)
    return donnees["Close"][tickers].dropna()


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
    periode = rendements.loc[debut:fin]
    return (1 + periode).prod() - 1