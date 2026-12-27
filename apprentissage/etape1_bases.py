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

def rendement_simple(prix_debut, prix_fin):
    return prix_fin / prix_debut - 1


def rendements_quotidiens(prix):
    resultats = []
    for i in range(1, len(prix)):
        resultats.append(rendement_simple(prix[i - 1], prix[i]))
    return resultats


def rendement_compose(rendements):
    croissance = 1
    for r in rendements:
        croissance = croissance * (1 + r)
    return croissance - 1


r_lvmh = rendements_quotidiens(prix_lvmh)
print(f"Vérif par les fonctions : {rendement_compose(r_lvmh):.2%}")
print(f"Vérif directe : {rendement_simple(prix_lvmh[0], prix_lvmh[-1]):.2%}")
print(f"Cas -50 % puis +50 % : {rendement_compose([-0.5, 0.5]):.2%}")

def rendement_portefeuille(portefeuille, rendements_jour):
    total = 0
    for ticker, poids in portefeuille.items():
        total = total + poids * rendements_jour[ticker]
    return total


rendements_jour = {"CW8.PA": 0.012, "MC.PA": -0.02, "AI.PA": 0.01, "OR.PA": 0.004}
print(f"Rendement du portefeuille : {rendement_portefeuille(portefeuille, rendements_jour):.2%}")