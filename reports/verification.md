# Local release verification

- Historical weather archive: 87,720 hourly rows across 5 locations, 0 duplicate or missing observations; source integrity checksum verified.
- DVC: all five stages executed successfully; `dvc status` reported Data and pipelines are up to date.
- Training: both candidate regressors evaluated on chronological validation; model bundle 489f80df7e47 generated; MLflow completed run recorded.
- Automated tests: 13 passed.
- Dependency health: pip check passed.
- Frontend: TypeScript checks and Vite production build passed.
- Local HTTP smoke test: dashboard, Swagger, model health and POST forecast passed.
- Live weather request: Open-Meteo returned 24 hourly forecast inputs.
- Browser interaction: location/profile switching, cloudy scenario, battery chart, theme, model monitoring and pipeline navigation passed.
- Evidently: optional drift report generated locally.
- Docker container build: not verified locally due to Docker Desktop engine HTTP 500; build is configured for GitHub Actions and Hugging Face.
- Hugging Face publication: pending account authentication (run scripts/publish_space.py).

Metrics refer to simulated energy labels; they are not field accuracy.
