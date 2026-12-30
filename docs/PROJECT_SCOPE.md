# MarketPulse v2 - Cahier des charges initial

Statut : version rendue (v1.0.0)
Date de rédaction : 25/12/2026
Date de rendu : 30/12/2026

## 1. Équipe

Dépôt : https://github.com/HENRIDVX/esilv-marketpulse-g01-tHANE
Groupe : g01, équipe HANE

| Membre | GitHub | Rôle principal |
|---|---|---|
| Henri Davroux | HENRIDVX | référent, analytics, release |
| Nicolas Piquet | NicolasPiquet | squelette du projet, dashboard |
| Adli Bouzguenda | adli-bouzguenda | données Yahoo, interaction du dashboard |
| Elias | eliasbejj | tests, CI, README final |


## 2. Question financière

Sur les 12 derniers mois, est ce que le luxe (LVMH) et l'énergie (TotalEnergies) ont fait mieux ou moins bien que le marché français (CAC 40) ?

## 3. Univers retenu

| Rôle | Nom | Ticker Yahoo | Place | Devise |
|---|---|---|---|---|
| Indice de référence | CAC 40 | ^FCHI | Euronext Paris | EUR (points) |
| Instrument A | LVMH | MC.PA | Euronext Paris | EUR |
| Instrument B | TotalEnergies | TTE.PA | Euronext Paris | EUR |

Pourquoi ce choix :
- les deux actions sont dans le CAC 40, donc on compare chaque action à son propre indice
- même place, même devise et même calendrier de cotation : les trois séries ont les mêmes jours ouvrés, l'alignement des dates reste simple
- deux secteurs très différents : le luxe dépend surtout de la consommation mondiale, l'énergie du prix du pétrole, les deux actions n'ont pas de raison de bouger pareil
- ce sont deux des plus grosses capitalisations du CAC 40, avec des données Yahoo complètes sur 1 an
- AAPL (utilisée en TD) et l'exemple MSFT / NVDA du sujet ne sont pas repris

Source : Yahoo Finance via la librairie yfinance (librairie de la communauté, pas une API officielle). Bloomberg n'est pas utilisé car on n'a pas d'accès autorisé.

## 4. Données

- Période : 1 an glissant jusqu'à la date de lancement (`period="1y"`)
- Fréquence : journalière (`interval="1d"`)
- Champs gardés : date, ticker, open, high, low, close, volume
- Prix utilisé pour les calculs : `close`, téléchargé avec `auto_adjust=False`

NDA : le CAC 40 (^FCHI) est un indice de prix, les dividendes n'y sont pas réinvestis. On prend donc aussi le close non ajusté des dividendes pour les deux actions, sinon on comparerait un rendement avec dividendes à un indice sans dividendes. Limite connue : le cours baisse le jour du détachement du dividende, surtout visible sur TotalEnergies qui verse un acompte chaque trimestre.

Gestion des jours non cotés et des valeurs manquantes :
- les week ends et les jours fériés d'Euronext n'existent dans aucune des trois séries, donc rien à faire
- on garde seulement les dates présentes dans les trois séries (dates communes)
- une date qui manque dans une seule série est retirée des trois, on n'interpole pas et on ne recopie pas la valeur de la veille
- le nombre de dates retirées est affiché dans le dashboard
- si une série est vide ou si Yahoo ne répond pas, le dashboard affiche un message explicite au lieu de planter

NDA : on retire les dates incomplètes plutôt que de les remplir, pour ne jamais inventer un prix.

## 5. KPI et graphiques

KPI calculés sur la période sélectionnée :
- performance cumulée de LVMH, de TotalEnergies et du CAC 40, en %
- écart de performance LVMH - CAC 40 et TotalEnergies - CAC 40, en points de %
- date de début, date de fin et nombre d'observations communes

Graphique principal : les trois séries en base 100, sur le même graphique.

Interaction minimum : un sélecteur de période (1 mois, 3 mois, 6 mois, 1 an). La base 100 et les KPI sont recalculés à partir du premier jour de la période choisie.

Croquis de la page :

```text
+----------------------------------------------------------+
| MarketPulse - LVMH et TotalEnergies vs CAC 40            |
| Source : Yahoo Finance, journalier, close non ajusté     |
| Période : [1M] [3M] [6M] [1A]                            |
+----------------------------------------------------------+
| Perf LVMH | Perf TotalEnergies | Perf CAC 40              |
| Écart LVMH vs CAC 40 | Écart TotalEnergies vs CAC 40     |
+----------------------------------------------------------+
|                                                          |
|        graphique base 100 : 3 courbes                    |
|                                                          |
+----------------------------------------------------------+
| du ... au ... | N observations | X dates retirées        |
+----------------------------------------------------------+
```

## 6. Architecture

```text
README.md
requirements.txt
.gitignore
docs/PROJECT_SCOPE.md
src/data/        récupération yahoo et normalisation
src/analytics/   alignement, rendements, base 100, écarts
src/app/         dashboard dash
tests/           tests pytest + données de test locales
scripts/         lancement et tests (bash, compatible linux et codespaces)
.github/workflows/  ci github actions
```

## 7. Backlog

Les tickets sont dans les Issues GitHub. Chaque ticket donne l'objectif, les critères d'acceptation, le développeur et le relecteur.

| Issue | Jalon | Contenu | Développeur | Relecteur |
|---|---|---|---|---|
| #1 | M0 | cahier des charges | Henri | Nicolas |
| #2 | M1 | squelette : structure, README, requirements, gitignore, scripts | Nicolas | Elias |
| #3 | M2 | données Yahoo des 3 séries sur 1 an, normalisation, valeurs manquantes | Adli | Henri |
| #4 | M2 | analytics : alignement, rendements, base 100, écarts | Henri | Adli |
| #5 | M2 | tests pytest et données de test locales | Elias | Henri |
| #6 | M3 | dashboard : 3 courbes, KPI, identification des actifs | Nicolas | Adli |
| #7 | M3 | sélecteur de période et messages d'erreur | Adli | Nicolas |
| #8 | M4 | CI : ruff et pytest sur chaque PR | Elias | Nicolas |
| #9 | M4 | release et tag SemVer | Henri | Elias |
| #10 | M4 | README final et test sur un clone propre | Elias | Adli |

Workflow : issue, branche depuis main à jour, commits, PR avec "Closes #n", revue par un autre membre, merge, puis mise à jour de main en local.

## 8. Lancement et tests

Lancement (Linux, Codespaces) :

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash scripts/run.sh
```

Tests : `pytest -q`. Les tests utilisent seulement des données locales dans `tests/`, sans appel à Yahoo.

CI prévue sur chaque PR (Python 3.12) : `ruff check .`, `ruff format --check .`, `pytest -q`.
Release : tag SemVer annoté (v1.0.0, ...) après merge dans main.

## 9. Risques et dépendances

- Yahoo Finance peut être indisponible ou limiter les requêtes : message d'erreur dans le dashboard, les tests n'en dépendent pas
- yfinance peut changer le format de ses données : la normalisation est isolée dans `src/data`
- l'application a besoin d'internet, les tests non
- les données de test sont des exemples et ne sont jamais présentées comme des données réelles

## 10. Exclusions

- pas de Bloomberg (pas d'accès autorisé)
- pas de déploiement, pas de Docker, pas de serveur
- pas d'indicateurs en plus dans le périmètre initial (volatilité, drawdown, corrélation, Sharpe)
- pas d'autres actifs que les trois ci dessus
- pas de données en temps réel

## 11. Travail réalisé

### Qui a fait quoi

| Issue | Contenu | Auteur | PR | Mergée par |
|---|---|---|---|---|
| - | cahier des charges, données Yahoo, analytics, premier dashboard, CI | Henri | commits directs sur main (25/12) | - |
| #1 | tests de la couche données avec un faux Yahoo | Adli | #2 | Elias |
| #3 | README (structure, installation, lancement) et script de tests | Nicolas | #4 | Nicolas |
| #5 | dashboard : KPI sur 2 lignes, libellés des actifs, tests du dashboard | Nicolas | #6 | Nicolas |
| #7 | présentation PowerPoint dans docs/ | Adli | #8 | Henri |
| #9 | README : sources et limites | Elias | #10 | Henri |
| #11 | tests : clôture non ajustée, récupération des 3 séries, alignement des dates | Elias | #12 | Henri |
| #13 | workflow de release (Elias), tags v0.1.0 à v0.3.0 (Adli) | Elias, Adli | #17 | Henri |
| #14 | mise a jour du cahier des charges et du README | Adli, Elias | #18, #19, #20 | Henri |
| #21 | roles reels dans le README et tableau a jour | Henri | voir l issue #21 | autre membre |
| #15 | mise à jour du nombre de tests dans la présentation | Adli | #16 | Henri |

### Versions

| Version | Commit | Date | Contenu |
|---|---|---|---|
| v0.1.0 | 951125b | 25/12/2026 | première version : données, analytics, dashboard, CI |
| v0.2.0 | a88d8e2 | 28/12/2026 | tests de la couche données (PR #2) |
| v0.3.0 | 2d02ead | 29/12/2026 | README, script de tests, dashboard retravaillé (PR #4 et #6) |
| v1.0.0 | dernier commit de main | 30/12/2026 | version rendue : README complet, 16 tests, présentation, workflow de release |

### Changements par rapport au plan

- la première version (données, analytics, dashboard, CI) a été poussée directement sur main par Henri le 25/12, avant la mise en place des Issues : le découpage prévu en section 7 n'a donc pas été suivi pour ces parties
- les Issues réelles ont été créées au fur et à mesure, leur numérotation ne correspond pas au backlog de la section 7
- Adli a fait les tests de la couche données au lieu de la récupération Yahoo, déjà écrite
- une présentation PowerPoint a été ajoutée dans docs/
- la release se fait avec un workflow lancé à la main depuis l'onglet Actions, qui relance la CI avant de créer le tag
- les tags v0.1.0 à v0.3.0 ont été posés après coup sur les anciennes étapes
