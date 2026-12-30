# esilv-marketpulse-g01-tHANE

MarketPulse v2 : LVMH et TotalEnergies face au CAC 40 sur 1 an (Python, Dash, Git, CI).

## Cahier des charges

Le périmètre du projet est décrit dans [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

## Équipe

Groupe g01, équipe HANE. Le détail des rôles et de qui a fait quoi est dans [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

| Membre | GitHub | Contributions |
|---|---|---|
| Henri Davroux | HENRIDVX | cahier des charges, donnees Yahoo, analytics, premier dashboard, CI, revues et merges, release |
| Nicolas Piquet | NicolasPiquet | README, script de tests, refonte du dashboard et tests du dashboard |
| Adli Bouzguenda | adli-bouzguenda | tests de la couche donnees, presentation, tags v0.x, mise a jour du cahier des charges et du README |
| Elias Bejjani | eliasbejj | README sources et limites, tests en plus, workflow de release |

## Structure du projet

```text
README.md                 présentation du projet
requirements.txt          dépendances Python (yfinance, dash, plotly, pytest, ruff)
pyproject.toml            configuration pytest (pythonpath = ["src"], testpaths = ["tests"])
.gitignore                fichiers et dossiers ignorés par Git
.gitattributes            fins de ligne normalisées en LF
docs/PROJECT_SCOPE.md     cahier des charges initial
src/data/yahoo.py         récupération Yahoo Finance et normalisation
src/analytics/compare.py  alignement des dates, filtrage par période, rendements, base 100 et écarts
src/app/dashboard.py      application Dash (courbes, KPI et interactions)
tests/                    tests pytest sur données locales (test_compare.py, test_yahoo.py, test_dashboard.py)
scripts/run.sh            script bash de lancement du dashboard
scripts/test.sh           script bash de lancement des tests locaux
.github/workflows/ci.yml  workflow CI GitHub Actions (ruff et pytest)
.github/workflows/release.yml  workflow de release manuel (tag vX.Y.Z et page de release)
```

## Installation et lancement

Prérequis : Python 3.12+ et une connexion internet (nécessaire pour récupérer les données Yahoo Finance).

Linux / macOS / Codespaces :

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash scripts/run.sh
```

Windows (PowerShell) :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH="src"; python -m app.dashboard
```

Le dashboard est ensuite accessible localement à l'adresse `http://127.0.0.1:8050`.

Pour lancer les tests locaux (sans appel à Yahoo Finance) : `bash scripts/test.sh` (Linux / macOS / Codespaces) ou `pytest -q`.

## Dashboard

L'interface est implémentée dans `src/app/dashboard.py` avec Dash et Plotly :

- **Identification des actifs et source** : affiche le titre (`MarketPulse - LVMH et TotalEnergies vs CAC 40`), les trois instruments suivis (`LVMH (MC.PA)`, `TotalEnergies (TTE.PA)`, `CAC 40 (^FCHI, indice) — Euronext Paris, EUR`) et la source (`Yahoo Finance, données journalières, clôture non ajustée`).
- **Sélecteur de période** : boutons radio `1M`, `3M`, `6M`, `1A` (`1A` par défaut). Chaque changement recalcule dynamiquement la base 100, les KPI et le bandeau d'information à partir du premier jour de la période choisie.
- **KPI affichés** (5 cartes sur 2 lignes) :
  - ligne 1 — performance cumulée en `%` pour chacun des trois actifs (`Perf LVMH`, `Perf TotalEnergies`, `Perf CAC 40`) ;
  - ligne 2 — écart de performance en points de `%` par rapport à l'indice (`Écart LVMH vs CAC 40`, `Écart TotalEnergies vs CAC 40`).
- **Graphique principal** : courbes Plotly comparant les 3 séries en **base 100** sur un même repère (`Date` en abscisse, `Base 100` en ordonnée) avec une ligne de référence horizontale à `100` et le survol unifié (`hovermode="x unified"`).
- **Bandeau d'information et gestion d'erreurs** : indique la date de début, la date de fin, le nombre d'observations communes sur la période sélectionnée ainsi que le nombre de dates retirées sur l'année (absentes d'au moins une série). Si Yahoo Finance est indisponible ou qu'aucune date commune n'existe, un message d'erreur explicite est affiché à la place du contenu sans faire planter l'application.

## CI et release

- **CI** (`.github/workflows/ci.yml`) : à chaque push sur `main` et à chaque pull request, GitHub Actions vérifie le code avec ruff (`ruff check` et `ruff format --check`), puis lance les tests pytest sur Linux en Python 3.12. Avant chaque commit, lancer `ruff format .` puis `ruff check .`.
- **Release** (`.github/workflows/release.yml`) : à lancer à la main depuis l'onglet **Actions**, puis **Release** et **Run workflow**, sur `main`, en indiquant la version (par exemple `v1.0.0`). Le workflow refuse une version qui n'est pas au format `vX.Y.Z` ou un tag qui existe déjà, relance la CI, puis crée le tag annoté et la page de release. Si la CI est rouge, aucun tag n'est créé.

## Versions

Les versions sont des tags annotés SemVer : v0.1.0, v0.2.0, v0.3.0, puis v1.0.0 pour la version rendue. Le tableau des versions est dans [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

Récupérer la version rendue :

```bash
git clone --branch v1.0.0 https://github.com/HENRIDVX/esilv-marketpulse-g01-tHANE.git
```

Dans un clone existant :

```bash
git fetch --tags
git checkout v1.0.0
```

## Sources et limites

- **Cours de clôture non ajusté** : le CAC 40 est un indice de prix, les dividendes n'y sont pas réinvestis. On prend donc aussi le cours non ajusté pour LVMH et TotalEnergies, sinon on ne comparerait pas la même chose.
- **Effet des dividendes** : avec ce choix, le cours baisse le jour du versement du dividende. C'est surtout visible pour TotalEnergies.
- **Dates manquantes** : on garde seulement les dates présentes dans les trois séries. Une date manquante est retirée partout, jamais interpolée ni recopiée, pour ne pas inventer de prix. Le dashboard affiche le nombre de dates retirées.
- **Disponibilité de Yahoo** : il faut une connexion internet pour lancer le dashboard. Si Yahoo ne répond pas ou renvoie une série vide, le dashboard affiche un message d'erreur au lieu de planter.