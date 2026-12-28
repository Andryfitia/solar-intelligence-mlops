"""Public REST API and bundled React UI."""
from __future__ import annotations

import json
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api.schemas.forecast import ForecastRequest
from api.schemas.response import ForecastResponse
from src.common import ROOT, MODEL, METRICS, DRIFT, config
from src.inference.forecast import run_forecast, artifact

app=FastAPI(title="HELIO | Solar Intelligence API",version="1.0.0",
            description="24-hour PV and load scenario forecasts using ML models trained on simulated energy targets with archived Madagascar weather. Includes physical battery simulation.")

# Same-origin Docker mode is the default. Only explicitly configured static origins
# receive browser access when the frontend is hosted separately.
cors_origins = [item.strip().rstrip("/") for item in os.getenv("HELIO_CORS_ORIGINS", "").split(",") if item.strip()]
if cors_origins:
    app.add_middleware(CORSMiddleware, allow_origins=cors_origins,
                       allow_methods=["GET", "POST", "OPTIONS"],
                       allow_headers=["Content-Type"], allow_credentials=False)

@app.get("/health",tags=["System"])
def health():
    try:
        metadata=artifact()["metadata"]
        return {"status":"ok","model_ready":True,"model_version":metadata["version"]}
    except Exception:
        return JSONResponse({"status":"unavailable","model_ready":False},status_code=503)

@app.get("/api/v1/config",tags=["System"])
def settings():
    cfg=config()
    return {k:cfg[k] for k in ("sites","profiles","timezone")}

@app.get("/api/v1/model",tags=["MLOps"])
def model_info():
    if not METRICS.exists():
        raise HTTPException(503,"Model evaluation report is unavailable. Run dvc repro.")
    return json.loads(METRICS.read_text(encoding="utf-8"))

@app.get("/api/v1/monitoring",tags=["MLOps"])
def monitoring():
    if not DRIFT.exists():
        raise HTTPException(503,"Drift report is unavailable. Run dvc repro.")
    return json.loads(DRIFT.read_text(encoding="utf-8"))

@app.post("/api/v1/forecast",tags=["Predictions"],response_model=ForecastResponse)
def forecast(request:ForecastRequest):
    if not MODEL.exists():
        raise HTTPException(503,"Model artifact not available. Run dvc repro.")
    return run_forecast(request.model_dump())

@app.get("/api/v1/forecast/demo",tags=["Predictions"],response_model=ForecastResponse)
def demo():
    return forecast(ForecastRequest())

frontend=ROOT/"frontend"/"dist"
if frontend.is_dir() and (frontend/"index.html").is_file():
    app.mount("/",StaticFiles(directory=frontend,html=True),name="dashboard")
else:
    @app.get("/",include_in_schema=False)
    def root():
        return {"name":"HELIO","docs":"/docs","demo":"/api/v1/forecast/demo","dashboard":"Run pnpm --dir frontend build or start Vite."}
