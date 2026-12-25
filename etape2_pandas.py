import pandas as pd
import yfinance as yf

portefeuille = {"CW8.PA": 0.50, "MC.PA": 0.20, "AI.PA": 0.15, "OR.PA": 0.15}
tickers = list(portefeuille.keys())

donnees = yf.download(tickers, start="2020-01-01", auto_adjust=True, progress=False)
prix = donnees["Close"][tickers]

print(prix.head())
print(prix.tail())
print("Taille du tableau :", prix.shape)

print("Valeurs manquantes par ligne :")
print(prix.isna().sum())

prix = prix.dropna()

rendements = prix.pct_change().dropna()
print(rendements.head())

base100 = 100 * (1 + rendements).cumprod()

perf_par_rendements = (1 + rendements).prod() - 1
perf_directe = prix.iloc[-1] / prix.iloc[0] - 1

print("Performance totale, calculée par composition :")
print(perf_par_rendements)
print("Performance totale, calculée directement :")
print(perf_directe)

poids = pd.Series(portefeuille)
rendement_ptf = (rendements * poids).sum(axis=1)
base100["Portefeuille"] = 100 * (1 + rendement_ptf).cumprod()

print(base100.tail().round(2))

import plotly.express as px
fig = px.line(base100, title="Performance base 100 depuis 2020")
fig.show()