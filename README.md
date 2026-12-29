[Français](README.md) · [English](README.en.md)

# HELIO · Prévision solaire et autonomie énergétique

HELIO simule sur 24 heures la production solaire, la consommation et la charge d’une batterie dans cinq villes de Madagascar. Comparez les scénarios pour repérer les heures de déficit.

**[Ouvrir le tableau de bord](https://huggingface.co/spaces/ANF001/helio-solar-intelligence)** · [API](https://helio-solar-intelligence.onrender.com/docs) · [Télécharger les données](https://raw.githubusercontent.com/Andryfitia/solar-intelligence-mlops/main/data/downloads/HELIO-datasets.zip)

## Architecture

[![Les six étapes du pipeline HELIO](docs/architecture/helio-pipeline-free.png)](docs/architecture/helio-pipeline-free.svg)

[GitHub Actions](.github/workflows/ci.yml) exécute le [pipeline DVC](dvc.yaml), teste FastAPI et construit l’image Docker. Après validation sur main, le workflow publie l’interface React sur Spaces. Render déploie séparément l’API avec le modèle enregistré dans Git.

## Tester une prévision

Dans [Swagger](https://helio-solar-intelligence.onrender.com/docs), ouvrez `POST /api/v1/forecast`, cliquez sur **Try it out**, collez la requête puis cliquez sur **Execute**.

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

L’école produit **17,61 kWh**. Après décharge de la batterie, il manque **0,404 kWh** sur trois heures. Passez à `clear` pour comparer. Si une batterie plus grande réduit le déficit, **Essayer cette capacité** ouvre les réglages proposés.

[Comparaison du stockage sur 120 scénarios](docs/storage.fr.md) · [Code de l’API](api/main.py)

## Évaluation des modèles

[L’entraînement](src/training/train.py) compare la régression Ridge et le gradient boosting par histogrammes. Le boosting obtient la plus faible MAE en validation pour les deux cibles. Le tableau présente les résultats du test d’octobre à décembre 2025.

| Cible horaire simulée | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Production solaire (kWh/kWc) | 0,00576 | 0,01160 | 0,9979 |
| Part de la consommation quotidienne | 0,00424 | 0,00612 | 0,9422 |

Les [données météo](data/raw/weather-source.json) de 2024 et 2025 proviennent d’ERA5 (ECMWF/Copernicus) via [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), sous licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). HELIO simule les deux cibles électriques. La précision sur le terrain reste à vérifier.

[Fiche des modèles](docs/model-card.md) · [Métriques](reports/metrics/evaluation.json) · [Dérive](reports/metrics/drift.json)

## Lancer le projet sous Windows

Installez Python 3.12, Git, Node.js 24 et pnpm 12.6.0. À la racine du dépôt, exécutez les commandes suivantes.

```powershell
.\Setup.ps1
.\Start.cmd
```

[Interface locale](http://127.0.0.1:8000) · [Guide de déploiement](docs/runbooks/free-deployment.md)
