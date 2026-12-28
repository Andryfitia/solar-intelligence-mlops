# Final MLOps submission

The assignment asks for three items.

1. **Capture pipeline / architecture complete.** Submit `docs/architecture/helio-pipeline-free.png` and a screenshot of the successfully executed DVC pipeline if desired. The architecture image is generated from the actual implementation.
2. **Repository with AI source and API endpoint.** Provide the public GitHub repository link and show `src/training/train.py`, `dvc.yaml`, `dvc.lock`, `api/main.py` and deployed Swagger UI. Demonstrate POST /api/v1/forecast.
3. **Final deployed link.** [Hugging Face Static Space](https://huggingface.co/spaces/ANF001/helio-solar-intelligence) calls [FastAPI on Render](https://helio-solar-intelligence.onrender.com/docs).

## Presentation (5 minutes)

- Open the HELIO dashboard. Choose Fianarantsoa and School, enter an energy system, run the forecast.
- Switch to Heavy cloud, compare generation, coverage, battery and recommendations.
- Open Models & monitoring. Explain chronological splits, tested candidate models, held-out metrics and weather drift.
- Open MLOps pipeline and explain the source, validation, feature stages, DVC lock, MLflow experiments and container.
- Open /docs. Execute POST /api/v1/forecast with JSON: {"site":"fianarantsoa","profile":"school","pv_kwp":8,"battery_kwh":16,"daily_kwh":24}.
- Mention that the weather archive is real historical reanalysis, while PV and electricity targets are simulated. Demand estimation is a learned distribution of a user-supplied daily amount.

## Local evidence

- `dvc dag` shows dependencies.
- `dvc metrics show` presents evaluation and monitoring metrics.
- Open MLflow with Start-MLflow.cmd and navigate to http://127.0.0.1:5000.
- `reports/figures/evaluation.png` plots held-out simulated labels and predictions.

[Public forecast captured in Chrome](../architecture/forecast.png)
