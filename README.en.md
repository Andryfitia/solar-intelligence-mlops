[Français](README.md) · [English](README.en.md)

# HELIO · Solar energy planning

HELIO simulates 24 hours of solar production, electricity demand and battery use for five cities in Madagascar. Compare scenarios to see when electricity runs short.

**[Open dashboard](https://huggingface.co/spaces/ANF001/helio-solar-intelligence)** · [API](https://helio-solar-intelligence.onrender.com/docs) · [Download datasets](https://raw.githubusercontent.com/Andryfitia/solar-intelligence-mlops/main/data/downloads/HELIO-datasets.zip)

## Architecture

[![Six stages of the HELIO pipeline](docs/architecture/helio-pipeline-en.png)](docs/architecture/helio-pipeline-en.svg)

[GitHub Actions](.github/workflows/ci.yml) runs the [DVC pipeline](dvc.yaml), tests FastAPI and builds the Docker image. After checks pass on main, it publishes the React dashboard to Spaces. Render independently deploys the API with the model stored in Git.

## Try a forecast

In [Swagger](https://helio-solar-intelligence.onrender.com/docs), select `POST /api/v1/forecast`, then **Try it out**. Paste the request and select **Execute**.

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

The school produces **17.61 kWh**. After battery discharge, **0.404 kWh** remains unmet over three hours. Switch to `clear` and compare. When more storage would help, **Try this capacity** opens the proposed settings for review.

[Battery comparison across 120 scenarios](docs/storage.en.md) · [API source](api/main.py)

## Model evaluation

[Training](src/training/train.py) compares Ridge and histogram gradient boosting. Boosting achieved lower validation MAE on both targets. The table shows results for October–December 2025.

| Simulated hourly target | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Solar output (kWh/kWp) | 0.00576 | 0.01160 | 0.9979 |
| Share of daily demand | 0.00424 | 0.00612 | 0.9422 |

[Weather data](data/raw/weather-source.json) comes from ERA5 (ECMWF/Copernicus) via [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), 2024–2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). HELIO simulates both electrical targets. Field accuracy remains unverified.

[Model card](docs/model-card.md) · [Metrics](reports/metrics/evaluation.json) · [Drift](reports/metrics/drift.json)

## Run locally on Windows

Install Python 3.12, Git, Node.js 24 and pnpm 12.6.0. Run these commands from the repository root.

```powershell
.\Setup.ps1
.\Start.cmd
```

[Local dashboard](http://127.0.0.1:8000) · [Deployment guide](docs/runbooks/free-deployment.md)
