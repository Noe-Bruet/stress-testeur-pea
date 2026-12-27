import plotly.express as px
import risk_engine

portefeuille = {"CW8.PA": 0.50, "MC.PA": 0.20, "AI.PA": 0.15, "OR.PA": 0.15}
tickers = list(portefeuille.keys())
indice = "^FCHI"  # le CAC 40, notre indice de référence

prix = risk_engine.telecharger_prix(tickers + [indice], "2020-01-01")
tous_rendements = risk_engine.calculer_rendements(prix)
rendements_marche = tous_rendements[indice]
rendements = tous_rendements[tickers]
rendements["Portefeuille"] = risk_engine.rendement_portefeuille(rendements, portefeuille)

# 1. Corrélations
correlation = risk_engine.matrice_correlation(rendements[tickers])
print("Matrice de corrélation :")
print(correlation.round(2))

# 2. Volatilité du portefeuille : deux méthodes qui doivent donner le même chiffre
vol_directe = risk_engine.volatilite_annualisee(rendements)["Portefeuille"]
vol_matricielle = risk_engine.volatilite_par_covariance(rendements, portefeuille)
print(f"\nVolatilité du portefeuille (série directe) : {vol_directe:.4%}")
print(f"Volatilité du portefeuille (formule matricielle) : {vol_matricielle:.4%}")

# 3. Bêtas
print("\nBêta par rapport au CAC 40 :")
print(risk_engine.calculer_betas(rendements, rendements_marche).round(2))

# 4. Stress tests historiques
rendements["CAC 40"] = rendements_marche
scenarios = {
    "Krach Covid (19/02/2020 - 18/03/2020)": ("2020-02-19", "2020-03-18"),
    "Hausse des taux (03/01/2022 - 30/09/2022)": ("2022-01-03", "2022-09-30"),
}
for nom, (debut, fin) in scenarios.items():
    print(f"\nStress test : {nom}")
    print(risk_engine.performance_periode(rendements, debut, fin).round(4))

# 5. Carte des corrélations
fig = px.imshow(
    correlation,
    text_auto=".2f",
    color_continuous_scale="RdBu_r",
    zmin=-1,
    zmax=1,
    title="Matrice de corrélation des rendements quotidiens",
)
fig.write_html("correlation.html", auto_open=True)