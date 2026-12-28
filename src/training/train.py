from __future__ import annotations

import os
# Keep laptop CPU and CI resource usage bounded.
os.environ.setdefault("OMP_NUM_THREADS","4")
os.environ.setdefault("OPENBLAS_NUM_THREADS","4")

import json
from hashlib import sha256 as digest
import joblib
import mlflow
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from src.common import ROOT, PROCESSED, MODEL, METRICS, SOURCE, RAW, config, sha256, write_json
from src.features.build import FEATURES, LOAD_FEATURES, WEATHER

def score(actual, predicted):
    return {"mae":float(mean_absolute_error(actual,predicted)),
            "rmse":float(np.sqrt(mean_squared_error(actual,predicted))),
            "r2":float(r2_score(actual,predicted))}

def predict(model, frame, columns, solar=False):
    y = np.clip(model.predict(frame[columns]),0,1.25 if solar else 1.0)
    if solar:
        y = np.where(frame.shortwave_radiation.to_numpy() <= 1,0,y)
    return y

def fit_task(df, columns, target, solar):
    train, val, test = (df[df.split == s].copy() for s in ("train","validation","test"))
    assert len(train) and len(val) and len(test)
    baseline = train.groupby(["hour"] if solar else ["profile","hour"])[target].mean()
    keys = test.hour if solar else pd.MultiIndex.from_frame(test[["profile","hour"]])
    base_pred = baseline.reindex(keys).to_numpy()
    candidates = {
        "HistGradientBoosting": HistGradientBoostingRegressor(max_iter=110, learning_rate=0.09, max_leaf_nodes=25, l2_regularization=0.05, random_state=42),
        "Ridge": make_pipeline(StandardScaler(),Ridge(alpha=1.0)),
    }
    fitted, validation = {}, {}
    for name, model in candidates.items():
        with threadpool_limits(limits=4):
            model.fit(train[columns],train[target])
            fitted[name]=model
            validation[name]=score(val[target], predict(model,val,columns,solar))
        print(f"{target} {name} validation MAE: {validation[name]['mae']:.6f}",flush=True)
    name = min(validation,key=lambda n: validation[n]["mae"])
    # Do not tune on the held-out test period.
    with threadpool_limits(limits=4):
        y = predict(fitted[name],test,columns,solar)
    result = {"selected":name,"validation_candidates":validation,"test":score(test[target],y),
              "hourly_mean_baseline_test":score(test[target],base_pred),
              "rows":{"train":len(train),"validation":len(val),"test":len(test)},
              "unit":"kWh per kWp per hour" if solar else "fraction of daily energy"}
    sample = test[(test.site=="antananarivo") & ((test.profile=="household") if not solar else True)].iloc[:168].copy()
    sample["predicted"] = predict(fitted[name],sample,columns,solar)
    sample = sample[["timestamp",target,"predicted"]].rename(columns={target:"actual"})
    return fitted[name],result,sample

def main():
    cfg = config()
    solar_df = pd.read_parquet(PROCESSED/"solar.parquet")
    demand_df = pd.read_parquet(PROCESSED/"demand.parquet")
    solar,solar_stats,solar_sample = fit_task(solar_df, FEATURES, "pv_per_kwp", True)
    demand,demand_stats,demand_sample = fit_task(demand_df, LOAD_FEATURES, "load_fraction", False)
    source=json.loads(SOURCE.read_text(encoding="utf-8"))
    climate=solar_df[solar_df.split=="train"].groupby(["site","month","hour"])[WEATHER].mean().reset_index()
    # Use stable weather/config/content version, independently of run UUID.
    model_version=digest((sha256(RAW)+sha256(ROOT/"configs/project.json")+sha256(ROOT/"src/training/train.py")+sha256(ROOT/"src/features/build.py")).encode()).hexdigest()[:12]
    metadata={
        "version":model_version, "sklearn_version":sklearn.__version__,
        "dataset":source["dataset"], "provider":source["provider"], "weather_rows":source["rows"],
        "start":source["start"],"end":source["end"],"validation_start":cfg["validation_start"],"test_start":cfg["test_start"],
        "target_provenance":"Simulated PV production and normalized demand profiles, conditioned on archived weather.",
        "solar":solar_stats,"demand":demand_stats,
        "warning":"Metrics compare models with simulated targets. No real-world predictive accuracy has been established.",
    }
    MODEL.parent.mkdir(parents=True,exist_ok=True)
    joblib.dump({"metadata":metadata,"solar":solar,"demand":demand,"weather":climate},MODEL,compress=3)
    write_json(METRICS,metadata)
    output=ROOT/"reports/metrics"
    solar_sample.to_csv(output/"solar-holdout.csv",index=False)
    demand_sample.to_csv(output/"demand-holdout.csv",index=False)
    # Experiment tracking uses a local database so no external token is required.
    uri=os.environ.get("MLFLOW_TRACKING_URI","sqlite:///helio-mlflow.db")
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment("HELIO solar + demand forecasting")
    with mlflow.start_run(run_name=f"helio-{model_version}") as run:
        mlflow.log_params({"dataset_sha256":sha256(RAW),"version":model_version,"solar_model":solar_stats["selected"],"demand_model":demand_stats["selected"],"seed":cfg["seed"],"validation_start":cfg["validation_start"],"test_start":cfg["test_start"]})
        for task, stats in [("solar",solar_stats),("demand",demand_stats)]:
            mlflow.log_metrics({f"{task}_test_{k}":v for k,v in stats["test"].items()})
            mlflow.log_metrics({f"{task}_baseline_{k}":v for k,v in stats["hourly_mean_baseline_test"].items()})
            for candidate, values in stats["validation_candidates"].items():
                mlflow.log_metrics({f"{task}_{candidate}_validation_{k}":v for k,v in values.items()})
        mlflow.log_artifact(str(MODEL),"models")
        mlflow.log_artifact(str(METRICS),"evaluation")
        mlflow.log_artifact(str(output/"solar-holdout.csv"),"evaluation")
        mlflow.log_artifact(str(output/"demand-holdout.csv"),"evaluation")
        print(f"MLflow run: {run.info.run_id}",flush=True)
    print(f"Model {model_version} saved: {MODEL.stat().st_size:,} bytes")

if __name__ == "__main__":
    main()
