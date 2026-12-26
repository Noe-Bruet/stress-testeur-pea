import risk_engine

portefeuille = {"CW8.PA": 0.50, "MC.PA": 0.20, "AI.PA": 0.15, "OR.PA": 0.15}
tickers = list(portefeuille.keys())

prix = risk_engine.telecharger_prix(tickers, "2020-01-01")
rendements = risk_engine.calculer_rendements(prix)
rendements["Portefeuille"] = risk_engine.rendement_portefeuille(rendements, portefeuille)

print("Volatilité annualisée :")
print(risk_engine.volatilite_annualisee(rendements).round(4))

drawdown = risk_engine.serie_drawdown(rendements)
print("\nDrawdown maximal :")
print(drawdown.min().round(4))
print("\nDate du point le plus bas :")
print(drawdown.idxmin())

vol = risk_engine.volatilite_annualisee(rendements)

moyenne_ponderee = 0
for ticker, poids in portefeuille.items():
    moyenne_ponderee = moyenne_ponderee + poids * vol[ticker]

print(f"\nMoyenne pondérée des volatilités : {moyenne_ponderee:.2%}")
print(f"Volatilité réelle du portefeuille : {vol['Portefeuille']:.2%}")
print(f"Effet de diversification : {moyenne_ponderee - vol['Portefeuille']:.2%}")