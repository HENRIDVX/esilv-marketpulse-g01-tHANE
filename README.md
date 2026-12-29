# esilv-marketpulse-g01-tHANE

MarketPulse v2 : LVMH et TotalEnergies face au CAC 40 sur 1 an (Python, Dash, Git, CI).

## Cahier des charges

Le périmètre du projet est décrit dans [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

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
tests/                    tests pytest sur données locales (test_compare.py, test_yahoo.py)
scripts/run.sh            script bash de lancement du dashboard
scripts/test.sh           script bash de lancement des tests locaux
.github/workflows/ci.yml  workflow CI GitHub Actions (ruff et pytest)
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

- **Identification des actifs et source** : affiche le titre (`MarketPulse : LVMH et TotalEnergies face au CAC 40`), les trois instruments suivis (`CAC 40 (^FCHI)`, `LVMH (MC.PA)`, `TotalEnergies (TTE.PA)`) et la source (`Yahoo Finance, données journalières, clôture non ajustée`).
- **Sélecteur de période** : boutons radio `1M`, `3M`, `6M`, `1A` (`1A` par défaut). Chaque changement recalcule dynamiquement la base 100, les KPI et le bandeau d'information à partir du premier jour de la période choisie.
- **KPI affichés** (5 cartes) :
  - performance cumulée en `%` pour chacun des trois actifs (`Perf CAC 40`, `Perf LVMH`, `Perf TotalEnergies`) ;
  - écart de performance en points de `%` par rapport à l'indice (`Écart LVMH vs CAC 40`, `Écart TotalEnergies vs CAC 40`).
- **Graphique principal** : courbes Plotly comparant les 3 séries en **base 100** sur un même repère (`Date` en abscisse, `Base 100` en ordonnée).
- **Bandeau d'information et gestion d'erreurs** : indique la date de début, la date de fin, le nombre d'observations communes sur la période sélectionnée ainsi que le nombre de dates retirées sur l'année (absentes d'au moins une série). Si Yahoo Finance est indisponible ou qu'aucune date commune n'existe, un message d'erreur explicite est affiché à la place du contenu sans faire planter l'application.
