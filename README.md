---
title: HELIO Solar Intelligence
emoji: ☀️
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
---

# ☀ HELIO — Solar Intelligence MLOps

**AI-powered solar forecasting and energy scenario planning for Madagascar.**

HELIO demonstrates the complete machine learning lifecycle, including documented data acquisition, verification, feature engineering, candidate-model selection, experiment tracking, versioned artifacts, REST inference, battery simulation, monitoring, automated testing and container deployment.

**GitHub:** [Andryfitia/solar-intelligence-mlops](https://github.com/Andryfitia/solar-intelligence-mlops)

**Live deployment:** [HELIO on Hugging Face Spaces](https://huggingface.co/spaces/ANF001/helio-solar-intelligence)

**Public API:** [Swagger documentation](https://helio-solar-intelligence.onrender.com/docs)

## Architecture

![HELIO pipeline architecture](docs/architecture/helio-pipeline-free.png)

The executable pipeline is specified in [dvc.yaml](dvc.yaml). Its dependency and output hashes are recorded in `dvc.lock`. The frozen source archive removes the need for a network request to reproduce training.

## Product

The dashboard supports five Madagascar cities, four demand profiles (household, school, small business and community facility), an hourly PV and consumption forecast, configurable battery storage and reserve, energy coverage and curtailment, shortage warnings, recommendations and CSV export. Choose typical, clear, heavy-cloud or live weather if available. Live weather gracefully falls back to documented climatology when unavailable.

## Dataset and methodology

- **Weather source:** Open-Meteo Historical Weather API, ERA5 reanalysis, 2024-01-01 to 2025-12-31, local Madagascar time. These are historical meteorological model estimates, not on-site meter readings.
- **Locations:** Antananarivo, Fianarantsoa, Mahajanga, Toamasina and Toliara.
- **Features:** temperature, shortwave solar irradiance, cloud cover, wind, geographic coordinates, cyclic hour/season and weekends.
- **Targets:** simulated PV energy per installed kWp from a transparent irradiance and cell-temperature model with modest random variability; simulated normalized hourly demand profiles. Demand is scaled to a daily electricity amount entered by the user. There is no learned daily consumption total or measured PV/load ground truth.
- **Chronological split:** training before 2025-07-01, validation from 2025-07-01 to 2025-09-30, untouched test from 2025-10-01 to 2025-12-31, across all five sites.
- **Model comparison:** HistGradientBoostingRegressor and Ridge, chosen by validation MAE. Reported test metrics use the held-out period. Hourly mean baseline is reported separately.
- **Battery:** deterministic one-hour energy balance, charge/discharge efficiency and power limits, reserve, storage losses and unmet demand in an isolated system. Shortage risk is a scenario classification, not a probability.
- **Monitoring:** population stability index (PSI), comparing held-out weather with the training distribution. Seasonality may explain drift. Review before retraining.

The data archive and SHA-256, acquisition URLs, units and timestamps are in [weather-source.json](data/raw/weather-source.json). Weather attribution: [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), ERA5 reanalysis by ECMWF/Copernicus. Weather data are provided under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); HELIO transforms them into engineering features and simulated target labels. Source API parameters use horizontal shortwave radiation and local hourly timestamps. See [data card](docs/data-card.md).

**Limitations:** This academic pilot has no measured energy labels, no validated grid-interaction or installation-sizing recommendations, no production telemetry, and no verified field accuracy. Results are planning scenarios for education. Do not automate electrical equipment or size a real installation solely from these estimates.

## Evaluation results

Model version: `489f80df7e47`. Held-out test, 2025-10-01 to 2025-12-31.

| Task | Selected model | MAE | RMSE | R² | Baseline MAE |
| --- | --- | ---: | ---: | ---: | ---: |
| Solar energy / kWp / hour | HistGradientBoosting | 0.0058 | 0.0116 | 0.998 | 0.0550 |
| Daily energy share | HistGradientBoosting | 0.0042 | 0.0061 | 0.942 | 0.0047 |

These metrics are against simulated targets. For demand, 0.0042 MAE is approximately 0.42 percentage points of the daily energy share. See the [model card](docs/model-card.md).

## Technologies

| Layer | Technologies |
| --- | --- |
| Data engineering | Python 3.12, Pandas, NumPy, Parquet |
| ML | Scikit-learn, joblib |
| Reproducibility | DVC, Git, frozen source archive |
| Experiments | MLflow with local SQLite |
| Monitoring | PSI drift statistics, dashboard, optional Evidently report |
| Serving | FastAPI, Pydantic, Uvicorn |
| Frontend | React, TypeScript, Vite, pnpm, Lucide |
| Verification | Pytest, GitHub Actions |
| Deployment | Render (Docker / FastAPI), Hugging Face Static Spaces (React) |

## Local quick start (Windows PowerShell)

Open this repository root in PyCharm and `frontend/` in WebStorm. Use `.venv/Scripts/python.exe` as the PyCharm project interpreter.

```powershell
powershell -ExecutionPolicy Bypass -File .\Setup.ps1
.\Start.cmd
```

- **Dashboard:** http://127.0.0.1:8000
- **Swagger API:** http://127.0.0.1:8000/docs
- **Health:** http://127.0.0.1:8000/health
- **MLflow:** run `Start-MLflow.cmd`, then http://127.0.0.1:5000

For an interactive drift report, install `requirements-monitoring.txt` and run `python -m monitoring.evidently_report`. Open `reports/evidently.html`.

For frontend hot reload run `pnpm --dir frontend dev` alongside the API.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /health | Model readiness |
| GET | /api/v1/config | Site/profile presets |
| GET | /api/v1/model | Actual model evaluation metadata |
| GET | /api/v1/monitoring | Drift backtest |
| GET | /api/v1/forecast/demo | Default scenario forecast |
| POST | /api/v1/forecast | Custom 24-hour forecast |
| GET | /docs | Interactive OpenAPI reference |

Example from PowerShell with the application running:

```powershell
$params = @{site="fianarantsoa"; profile="school"; pv_kwp=8; battery_kwh=16; daily_kwh=24; weather_mode="typical"}
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/v1/forecast -Method Post -ContentType "application/json" -Body ($params | ConvertTo-Json)
```

Returns 24 hourly predictions, summary, battery state, weather provenance and recommendations.

## Reproduce the MLOps pipeline

```powershell
$env:PATH = "$(Get-Location)\.venv\Scripts;$env:PATH"
python -m src.ingestion.weather
dvc repro
dvc dag
dvc metrics show
python -m pytest
pnpm --dir frontend build
```

The archive is already frozen in Git. Re-download only intentionally using `python -m src.ingestion.weather --force`. Commit the reviewed source, trained bundle and reports with the revised DVC lock. Large intermediate Parquet files and local MLflow state are ignored. See [evaluation report](reports/metrics/evaluation.json), [drift report](reports/metrics/drift.json) and [held-out plots](reports/figures/evaluation.png).

## Docker / Hugging Face Spaces

```powershell
docker compose up --build
```

The container serves dashboard and API on port 7860 using an already trained versioned model. It does not require an online training job. Hugging Face Spaces metadata is at the top of this README.

The public [Space](https://huggingface.co/spaces/ANF001/helio-solar-intelligence) serves React. It sends `POST /api/v1/forecast` to [FastAPI on Render](https://helio-solar-intelligence.onrender.com/docs). Allow time for a cold start. Render builds the Dockerfile from GitHub using the committed model. The Docker metadata above is for an optional single-container deployment.

[GitHub Actions](https://github.com/Andryfitia/solar-intelligence-mlops/actions/workflows/ci.yml) reproduces training, tests the API and builds and smoke-tests Docker. On main, after CI passes, the publish job checks the public API and CORS, then releases the React bundle using the repository secret `HF_TOKEN` scoped to this Space. Render deploys independently of this job. A new training run does not automatically promote a model. Review and commit the bundle and metrics before release.

[Deployment and recovery](docs/runbooks/free-deployment.md) | [Academic submission](docs/runbooks/submission.md)
