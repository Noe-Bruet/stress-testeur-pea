prix_debut = 380.55
prix_fin = 368.05
rendement = prix_fin / prix_debut - 1

print("Rendement brut :", rendement)
print(f"Rendement LVMH du 14 au 18 décembre : {rendement:.2%}")
prix_lvmh = [380.55, 370.40, 357.70, 362.95, 368.05]

print("Premier prix :", prix_lvmh[0])
print("Dernier prix :", prix_lvmh[-1])
print("Nombre de séances :", len(prix_lvmh))

rendements = []
for i in range(1, len(prix_lvmh)):
    r = prix_lvmh[i] / prix_lvmh[i - 1] - 1
    rendements.append(r)
    print(f"Séance {i} : {r:.2%}")
    croissance = 1
for r in rendements:
    croissance = croissance * (1 + r)

print(f"Rendement composé : {croissance - 1:.2%}")
print(f"Somme des rendements quotidiens : {sum(rendements):.2%}")
portefeuille = {
    "CW8.PA": 0.50,
    "MC.PA": 0.20,
    "AI.PA": 0.15,
    "OR.PA": 0.15,
}

print("Poids de LVMH :", portefeuille["MC.PA"])

for ticker, poids in portefeuille.items():
    print(f"{ticker} : {poids:.0%}")

total = sum(portefeuille.values())
print(f"Total des poids : {total:.0%}")

if abs(total - 1) > 0.0001:
    print("Attention : les poids ne font pas 100 %")
else:
    print("OK : les poids font bien 100 %")