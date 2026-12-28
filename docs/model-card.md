# HELIO model card

## Intended use

Educational and early-stage scenario planning for solar-powered households, schools, businesses and community sites in Madagascar. This model is not validated for equipment control, reference design, or operational energy forecasting.

## Training

The training process uses the archived 2024–2025 ERA5 weather dataset and reproducible engineering/synthetic energy labels. HistGradientBoostingRegressor and regularized linear regression (Ridge) are compared on a chronological validation split. The minimum-validation-MAE candidate is selected separately for solar generation and hourly demand share. The held-out test period is never used to choose candidates.

- Solar prediction unit: hourly kWh per installed kWp; multiply by user-specified installed capacity.
- Demand prediction unit: fraction of daily kWh. Nonnegative forecasts are normalized over the day, then multiplied by user-supplied daily energy demand.
- Battery dispatch is a deterministic energy-balance simulation and is not a learned model.

Current metrics and candidate comparison are recorded in reports/metrics/evaluation.json. The model bundle includes metadata and training-only weather climatology, plus both selected fitted estimators. The artifact is serialized with joblib, and should only be loaded from a trusted repository.

## Drift and evaluation

The independent test comparison uses the final quarter of 2025. The held-out hourly mean baseline, MAE, RMSE and R² are included in evaluation.json. PSI is a weather-distribution comparison with heuristic review thresholds. It is a backtest, not production monitoring. MLflow logs candidate-validation and selected-model test values, a model version, source dataset hash and artifacts after each training run.

## Known limitations

Targets are simulated rather than metered; performance metrics cannot prove real electricity forecast accuracy. Geometry, panel angle, equipment shading, inverter clipping, battery aging, grid interactions and measured demand patterns are not modeled in detail. Use field measurements and professional review before real deployment.
