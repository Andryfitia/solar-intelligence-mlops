---
title: HELIO Solar Intelligence
emoji: ☀️
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
---

<img src="frontend/public/helio-aluminium.svg" alt="HELIO" width="210">

[Français](README.md) · [English](README.en.md)　 | 　[Hugging Face Spaces](https://huggingface.co/spaces/ANF001/helio-solar-intelligence) · [FastAPI](https://helio-solar-intelligence.onrender.com/docs) · [CI/CD](https://github.com/Andryfitia/solar-intelligence-mlops/actions/workflows/ci.yml)

# Prévision solaire et autonomie énergétique à Madagascar

Une école de Fianarantsoa peut-elle couvrir ses besoins pendant une journée très nuageuse ? HELIO estime la production solaire, répartit la consommation sur 24 heures et simule une batterie hors réseau. Modifiez la météo, la puissance des panneaux ou le stockage pour repérer les heures de déficit.

**[Télécharger les trois jeux de données](https://raw.githubusercontent.com/Andryfitia/solar-intelligence-mlops/main/data/downloads/HELIO-datasets.zip)** · [Tester l’API](https://helio-solar-intelligence.onrender.com/docs) · [Voir l’architecture](docs/architecture/helio-pipeline-free.png)

## Essayer le scénario de l’école

Dans Swagger, ouvrez `POST /api/v1/forecast`, cliquez sur **Try it out**, collez cette requête puis choisissez **Execute**. Le premier appel peut prendre un peu de temps si le serveur est en veille.

```json
{
  "site": "fianarantsoa",
  "date": "2025-10-01",
  "profile": "school",
  "pv_kwp": 8,
  "battery_kwh": 16,
  "daily_kwh": 24,
  "weather_mode": "cloudy"
}
```

La production simulée atteint 17,61 kWh. La batterie passe de 55 % à sa réserve de 15 %. Il manque environ 0,404 kWh sur trois heures. Remplacez `cloudy` par `clear` pour comparer. Le mode `typical` utilise les moyennes historiques par ville, mois et heure. Si les prévisions du mode `live` sont indisponibles, l’API utilise ces moyennes et renvoie un avertissement.

## Comment HELIO formule ses conseils

Une heure est en déficit si la batterie et les panneaux ne couvrent pas toute la demande. Le calcul ignore les résidus numériques inférieurs à 10⁻⁹ kWh. HELIO repère l’heure où le déficit est maximal et celle où le surplus solaire **après recharge** est le plus élevé. La quantité à déplacer se limite à la plus faible de ces deux valeurs, arrondie au Wh inférieur. Le conseil suppose que l’usage peut être décalé. Sans surplus, HELIO ne propose aucun décalage.

Quand on modifie la taille du système ou la demande, HELIO réutilise les prévisions horaires pour le même site, la même date, le même profil et le même scénario historique. Le bilan de la batterie et les conseils sont recalculés à chaque demande. Le mode en direct interroge toujours le service météo. Le [test de performance](scripts/benchmark_forecast.py) chronomètre 40 simulations locales après préchauffage et vérifie 100 déficits connus de 1 à 100 Wh. Il évalue les règles de décision indépendamment de la précision des modèles.

## Architecture

![Entraînement, déploiement et suivi de HELIO](docs/architecture/helio-pipeline-free.png)

[SVG modifiable](docs/architecture/helio-pipeline-free.svg) | [PNG 3200 x 1880](docs/architecture/helio-pipeline-free.png)

Hugging Face Spaces héberge l’interface React. Render exécute FastAPI dans un conteneur Docker. GitHub Actions reproduit l’entraînement, teste l’API et construit l’image. Après validation sur main, le workflow publie l’interface. Render déploie séparément le modèle enregistré dans Git. Un nouvel entraînement ne remplace donc pas automatiquement le modèle en production.

## Données et évaluation

[CSV · ZIP](https://raw.githubusercontent.com/Andryfitia/solar-intelligence-mlops/main/data/downloads/HELIO-datasets.zip) · [ERA5 · CSV.GZ](https://raw.githubusercontent.com/Andryfitia/solar-intelligence-mlops/main/data/raw/weather.csv.gz) · [Open-Meteo](data/raw/weather-source.json)

| Fichier | Lignes | Contenu d’une ligne |
| --- | ---: | --- |
| weather.csv | 87 720 | Une heure de météo ERA5 dans une ville |
| solar.csv | 87 720 | Variables horaires et production simulée par kWc |
| demand.csv | 350 880 | Part simulée de la consommation quotidienne pour une heure et un profil |

Les relevés couvrent 2024 et 2025 à Antananarivo, Fianarantsoa, Mahajanga, Toamasina et Toliara. Filtrez un seul profil avant de joindre les tables sur `site` et `timestamp`. Météo fournie par [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), réanalyse ERA5 par ECMWF/Copernicus ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). HELIO ajoute les [variables et les cibles électriques simulées](src/features/build.py).

[L’entraînement](src/training/train.py) utilise les données disponibles jusqu’en juin 2025. Pour les deux tâches, le gradient boosting par histogrammes obtient une erreur absolue moyenne plus faible que Ridge en validation, de juillet à septembre. Le test d’octobre à décembre utilise les conditions météo archivées de chaque heure.

| Cible | MAE | RMSE | R² | MAE de la moyenne horaire |
| --- | ---: | ---: | ---: | ---: |
| Production horaire en kWh/kWc | 0,00576 | 0,01160 | 0,9979 | 0,05500 |
| Fraction de la consommation journalière | 0,00424 | 0,00612 | 0,9422 | 0,00467 |

**Limites.** Ces scores évaluent la reproduction des cibles simulées. La précision sur des installations réelles reste à mesurer. L’utilisateur fixe la demande quotidienne. Le [calcul de la batterie](src/inference/battery.py) applique des règles de bilan énergétique. Le taux de couverture dépend du scénario et ne garantit pas l’autonomie future. Le [suivi de dérive](reports/metrics/drift.json) compare deux périodes historiques hors ligne.

[Qualité des données](reports/metrics/data-quality.json) · [Scores détaillés](reports/metrics/evaluation.json) · [Graphiques](reports/figures/evaluation.png) · [Fiche modèle](docs/model-card.md) · [Déploiement](docs/runbooks/free-deployment.md)

## Exécuter le projet sous Windows

Utilisez Python 3.12, Git, Node 24 et pnpm 12.6.0. Lancez les deux premières commandes à la racine du dépôt, puis les vérifications dans un autre terminal. Pour le rapport Evidently facultatif, installez `requirements-monitoring.txt` et lancez `python -m monitoring.evidently_report` dans l’environnement.

```powershell
.\Setup.ps1
.\Start.cmd
```

[Dashboard](http://127.0.0.1:8000) · [Swagger](http://127.0.0.1:8000/docs) · [MLflow](http://127.0.0.1:5000) (`Start-MLflow.cmd`)

```powershell
$env:PATH = "$PWD\.venv\Scripts;$env:PATH"
dvc dag
dvc repro
dvc metrics show
python -m pytest -vv
python -m scripts.benchmark_forecast
python scripts/export_dataset.py
```

[GET /health](https://helio-solar-intelligence.onrender.com/health) · [GET /config](https://helio-solar-intelligence.onrender.com/api/v1/config) · [GET /model](https://helio-solar-intelligence.onrender.com/api/v1/model) · [GET /monitoring](https://helio-solar-intelligence.onrender.com/api/v1/monitoring) · [GET /forecast/demo](https://helio-solar-intelligence.onrender.com/api/v1/forecast/demo)

[DVC](dvc.yaml) · [DVC lock](dvc.lock) · [DAG](docs/architecture/dvc-dag.md) · [Dockerfile](Dockerfile) · [GitHub Actions](.github/workflows/ci.yml) · [Render](render.yaml) · [Spaces](scripts/publish_static_space.py)
