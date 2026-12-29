<img src="frontend/public/helio-aluminium.svg" alt="HELIO" width="210">

[Français](README.md) · [English](README.en.md)　 | 　[Hugging Face Spaces](https://huggingface.co/spaces/ANF001/helio-solar-intelligence) · [FastAPI](https://helio-solar-intelligence.onrender.com/docs) · [CI/CD](https://github.com/Andryfitia/solar-intelligence-mlops/actions/workflows/ci.yml)

# Solar energy planning in Madagascar

Can a school in Fianarantsoa meet a day’s electricity needs under heavy cloud? HELIO estimates solar output and hourly demand, then simulates an off-grid battery for 24 hours. Change the weather, panel capacity or storage to see when demand goes unmet.

**[Download the three datasets](https://raw.githubusercontent.com/Andryfitia/solar-intelligence-mlops/main/data/downloads/HELIO-datasets.zip)** · [Run the example](https://helio-solar-intelligence.onrender.com/docs) · [Explore the pipeline](docs/architecture/helio-pipeline-en.png)

## Try the school scenario

In Swagger, open `POST /api/v1/forecast`, select **Try it out**, paste this request and select **Execute**. The free API may need time to wake up.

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

The simulated school receives 17.61 kWh of solar production. Its battery starts at 55% and reaches its 15% reserve. About 0.404 kWh goes unserved over three hours. Switch to `clear` to compare. The `typical` mode uses historical averages by site, month and hour. If `live` weather is unavailable, the API returns those averages and a warning.

## How Helio chooses its advice

An hour counts as a shortage whenever demand remains unmet after battery discharge. The calculation ignores numerical residue below 10⁻⁹ kWh. Helio pairs the hour of greatest shortage with the hour of greatest unused solar production **after charging**. It suggests at most the smaller of those two amounts, rounded down to whole Wh. A suggestion assumes that the user can move that load. No surplus means no shift suggestion.

When you adjust system size or demand, Helio reuses the hourly rates for the same site, date, profile and historical scenario. It recalculates storage and advice on every request. Live weather always triggers a new lookup. Run [the benchmark](scripts/benchmark_forecast.py) to time 40 warm forecasts locally and check 100 known shortages between 1 and 100 Wh. This checks the decision rules independently of model accuracy.

## Architecture

![HELIO training, delivery and monitoring](docs/architecture/helio-pipeline-en.png)

[Editable SVG](docs/architecture/helio-pipeline-en.svg) | [PNG 3200 x 1880](docs/architecture/helio-pipeline-en.png)

The React interface runs on a static Hugging Face Space. FastAPI runs in Docker on Render. GitHub Actions reproduces training, tests the API and builds the container. After checks pass on main, it publishes the dashboard. Render builds independently from the committed model. Training alone does not promote a model.

## Data and evaluation

[CSV · ZIP](https://raw.githubusercontent.com/Andryfitia/solar-intelligence-mlops/main/data/downloads/HELIO-datasets.zip) · [ERA5 · CSV.GZ](https://raw.githubusercontent.com/Andryfitia/solar-intelligence-mlops/main/data/raw/weather.csv.gz) · [Open-Meteo](data/raw/weather-source.json)

| File | Rows | One row represents |
| --- | ---: | --- |
| weather.csv | 87,720 | One hour of ERA5 weather at one site |
| solar.csv | 87,720 | Hourly features and simulated output per kWp |
| demand.csv | 350,880 | One profile’s simulated share of daily consumption for one hour |

The archive covers 2024–2025 in Antananarivo, Fianarantsoa, Mahajanga, Toamasina and Toliara. Select one demand profile before joining on `site` and `timestamp`. Weather by [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), ERA5 by ECMWF/Copernicus ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). HELIO adds [features and simulated electrical targets](src/features/build.py).

[Training](src/training/train.py) uses data through June 2025. Histogram gradient boosting beat Ridge on July–September validation MAE for both tasks. The October–December test uses archived hourly weather.

| Target | MAE | RMSE | R² | Hourly baseline MAE |
| --- | ---: | ---: | ---: | ---: |
| Solar yield, kWh/kWp per hour | 0.00576 | 0.01160 | 0.9979 | 0.05500 |
| Fraction of daily demand | 0.00424 | 0.00612 | 0.9422 | 0.00467 |

**Scope.** These scores measure how well the models reproduce simulated targets. Field accuracy remains unknown. Users supply daily energy demand. The [battery calculation](src/inference/battery.py) follows explicit energy balance rules. Coverage is a scenario result, not a reliability guarantee. The [drift check](reports/metrics/drift.json) compares historical periods offline.

[Data quality](reports/metrics/data-quality.json) · [Full scores](reports/metrics/evaluation.json) · [Plots](reports/figures/evaluation.png) · [Model card](docs/model-card.md) · [Deployment](docs/runbooks/free-deployment.md)

## Run locally on Windows

Use Python 3.12, Git, Node 24 and pnpm 12.6.0. Run the setup from the repository root. Use another terminal for the verification commands. For the optional Evidently report, install `requirements-monitoring.txt` and run `python -m monitoring.evidently_report` in the environment.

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
