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