# Stress-Testeur & Analyseur de Risque PEA

Application web d'analyse de risque d'un portefeuille d'actions et d'ETF de type PEA, avec simulateur « What-If » et stress tests historiques.

**Application en ligne** : *(lien à venir)*

> Outil pédagogique. Il décrit des données passées et ne constitue en aucun cas un conseil en investissement.

## Fonctionnalités

- Saisie libre du portefeuille (tickers Yahoo Finance et poids) et choix de la période d'analyse
- Indicateurs de risque : performance, rendement annualisé, volatilité, drawdown maximal, bêta vs CAC 40
- Performance en base 100 et matrice de corrélation
- Stress tests historiques : krach Covid (février-mars 2020) et hausse des taux (janvier-septembre 2022)
- Mode What-If : modification des poids, ajout ou retrait d'une ligne, comparaison avant / après de chaque indicateur

## Principe : calculer, décrire, ne jamais conseiller

Tous les calculs sont déterministes et réalisés en Python, dans `risk_engine.py`. L'application décrit l'effet chiffré d'une modification d'allocation, sans jugement de valeur : les écarts sont affichés sans code couleur « favorable / défavorable ».

## Méthodologie

| Indicateur | Formule |
|---|---|
| Rendement quotidien | $r_t = P_t / P_{t-1} - 1$, sur des prix ajustés des dividendes et des splits |
| Rendement du portefeuille | $r_{p,t} = \sum_i w_i \, r_{i,t}$, à poids constants (rééquilibrage quotidien) |
| Rendement annualisé (CAGR) | $(1 + R_{total})^{1/T} - 1$, avec $T$ la durée réelle en années |
| Volatilité annualisée | $\sigma_{an} = \sigma_{jour} \times \sqrt{252}$ |
| Volatilité du portefeuille | $\sigma_p = \sqrt{w^\top \Sigma \, w}$, vérifiée par le calcul direct sur la série du portefeuille |
| Drawdown | $DD_t = V_t / \max_{s \le t} V_s - 1$ ; le drawdown maximal est le minimum de $DD_t$ |
| Bêta | $\beta = \mathrm{Cov}(r_p, r_m) / \mathrm{Var}(r_m)$, avec le CAC 40 (^FCHI) comme marché |

## Limites

- Les résultats dépendent de la période choisie : ils décrivent le passé et ne préjugent pas de l'avenir.
- Hypothèse de poids constants (rééquilibrage quotidien), différente d'un portefeuille réel non rééquilibré.
- L'annualisation de la volatilité suppose des rendements indépendants d'un jour à l'autre.
- Le CAC 40 (^FCHI) est un indice hors dividendes, alors que les titres sont ajustés des dividendes.
- Les données proviennent de Yahoo Finance, une source gratuite et non officielle.
- Les stress tests rejouent des crises passées ; les crises futures peuvent être différentes.

## Stack technique

Python · pandas · NumPy · yfinance · Streamlit · Plotly

## Lancer l'application en local

```
git clone https://github.com/Noe-Bruet/stress-testeur-pea.git
cd stress-testeur-pea
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Structure du projet

```
app.py              Interface Streamlit
risk_engine.py      Moteur de calcul (aucun affichage)
requirements.txt    Dépendances et versions
apprentissage/      Scripts des étapes d'apprentissage
```

## Auteur

Noé Bruet, étudiant en L1 Sciences des Organisations à l'Université Paris Dauphine-PSL.