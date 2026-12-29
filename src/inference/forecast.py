from __future__ import annotations

import os
os.environ.setdefault("OMP_NUM_THREADS","2")
os.environ.setdefault("OPENBLAS_NUM_THREADS","2")
import logging
from functools import lru_cache
from datetime import date
import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from src.common import MODEL, config
from src.features.build import features, profile_features, FEATURES, LOAD_FEATURES, WEATHER
from src.ingestion.weather import request_weather
from src.inference.battery import dispatch, storage_comparison

log=logging.getLogger("helio")

@lru_cache(maxsize=1)
def artifact():
    # Load only the trusted, checked-in model produced by our training pipeline.
    return joblib.load(MODEL)

def get_weather(site, day: date, mode, bundle):
    template=bundle["weather"]
    frame=template[(template.site==site["id"]) & (template.month==day.month)].copy().sort_values("hour")
    if len(frame)!=24:
        raise ValueError("Incomplete climatology in trained model")
    frame["timestamp"]=[f"{day.isoformat()}T{hour:02d}:00" for hour in range(24)]
    frame["latitude"]=site["latitude"]; frame["longitude"]=site["longitude"]
    source="Historical monthly/hourly climatology"
    warning=None
    if mode=="live":
        try:
            forecast,_=request_weather(site,day.isoformat(),day.isoformat(),historical=False,timeout=9)
            if len(forecast)!=24 or forecast[WEATHER].isna().any().any():
                raise ValueError("Incomplete forecast response")
            frame=forecast
            source="Open-Meteo live weather forecast"
        except Exception as exc:
            log.warning("Live weather unavailable: %s",type(exc).__name__)
            warning="Live weather was unavailable for this date. Historical typical conditions are shown instead."
    elif mode=="clear":
        radiation=frame.shortwave_radiation.to_numpy()
        frame["shortwave_radiation"]=np.minimum(1150,radiation*1.28)
        frame["cloud_cover"]=frame.cloud_cover*0.25
        source="Clear-sky sensitivity scenario (modified climatology)"
    elif mode=="cloudy":
        frame["shortwave_radiation"]=frame.shortwave_radiation*0.42
        frame["cloud_cover"]=np.maximum(frame.cloud_cover,85)
        source="Heavy-cloud sensitivity scenario (modified climatology)"
    return features(frame),source,warning

def _energy(kwh):
    if kwh == 0:
        return "0 kWh"
    if kwh < 0.001:
        return "<1 Wh"
    if kwh < 0.1:
        return f"{kwh * 1000:.1f} Wh"
    return f"{kwh:.3f} kWh"


def recommendations(metrics, rows, args):
    advice = []
    if metrics["shortage_hours"]:
        advice.append({
            "level": "warning", "title": "Plan for unserved energy",
            "detail": (f"The simulation leaves {_energy(metrics['unmet_kwh'])} unserved "
                       f"over {metrics['shortage_hours']} h. Reduce non-essential demand or plan for backup power."),
        })
        # Only pair actual unmet demand with unused solar AFTER battery dispatch.
        # One hour on each side makes this a feasible upper bound for flexible demand.
        worst = max(rows, key=lambda row: row["unmet_kwh"])
        spare = max(rows, key=lambda row: row["curtailed_kwh"])
        available = min(worst["unmet_kwh"], spare["curtailed_kwh"])
        amount = int(available * 1000) / 1000  # Never round the advice above either limit.
        if amount >= 0.001:
            advice.append({
                "level": "info", "title": "Shift flexible loads",
                "shift": {"from_hour": worst["hour"], "to_hour": spare["hour"], "kwh": amount},
                "detail": (f"If demand is flexible, try moving up to {_energy(amount)} "
                           f"from {worst['hour']:02d}:00 to {spare['hour']:02d}:00 "
                           "when unused solar energy is highest. Times are local to Madagascar."),
            })
        storage = storage_comparison(rows, args)
        if storage:
            advice.append({
                "level": "info", "title": "Compare battery capacity", "storage": storage,
                "detail": (f"With the original load schedule, a {storage['capacity_kwh']:.1f} kWh battery "
                           f"starting at {storage['initial_soc_pct']:.2f}% reduces the simulated shortfall by "
                           f"{_energy(storage['avoided_kwh'])}. Remaining shortfall is "
                           f"{_energy(storage['remaining_kwh'])}. Starting energy relative to reserve stays fixed."),
            })
    else:
        advice.append({"level":"good","title":"Demand covered in this scenario","detail":"The modeled PV and battery supply the chosen daily demand. Actual conditions may differ."})
    if not metrics["shortage_hours"] and metrics["curtailed_kwh"]>max(0.3,metrics["pv_kwh"]*0.08):
        advice.append({"level":"info","title":"Use available solar surplus","detail":f"About {metrics['curtailed_kwh']:.1f} kWh is curtailed. Schedule flexible loads during solar production hours before considering added storage."})
    if metrics["final_soc_pct"]<args["reserve_pct"]+5 and args["battery_kwh"]>0:
        advice.append({"level":"warning","title":"Battery reserve is low","detail":"Battery state of charge is close to the selected reserve at the end of the modeled day. Preserve critical loads and compare a lower-demand or greater-storage scenario."})
    advice.append({"level":"info","title":"Compare weather scenarios","detail":"Use cloudy and clear conditions to explore sensitivity. Forecasts use simulated energy targets, so results are for planning and education."})
    return advice

def _predict(site, day, mode, profile, bundle):
    weather, source, warning = get_weather(site, day, mode, bundle)
    load_features = profile_features(weather, profile)
    with threadpool_limits(limits=2):
        solar = np.clip(bundle["solar"].predict(weather[FEATURES]), 0, 1.25)
        share = np.maximum(0, bundle["demand"].predict(load_features[LOAD_FEATURES]))
    solar = np.where(weather.shortwave_radiation.to_numpy() <= 1, 0, solar)
    total = share.sum()
    share = share / total if total > 0 else np.ones(24) / 24
    columns = ["hour", "timestamp", "temperature_2m", "shortwave_radiation", "cloud_cover"]
    observations = tuple(weather[columns].itertuples(index=False, name=None))
    return tuple(solar), tuple(share), observations, source, warning


@lru_cache(maxsize=128)
def _historical(site_id, latitude, longitude, day, mode, profile, version):
    # Only immutable rates and weather are shared. Never store user energy inputs.
    site = {"id": site_id, "latitude": latitude, "longitude": longitude}
    return _predict(site, day, mode, profile, artifact())


def run_forecast(args):
    site = next(s for s in config()["sites"] if s["id"] == args["site"])
    bundle = artifact()
    day, mode, profile = args["date"], args["weather_mode"], args["profile"]
    if mode == "live":
        rates = _predict(site, day, mode, profile, bundle)
    else:
        rates = _historical(site["id"], site["latitude"], site["longitude"], day, mode,
                            profile, bundle["metadata"]["version"])
    solar_rate, load_share, observations, weather_source, weather_warning = rates
    pv = np.asarray(solar_rate) * args["pv_kwp"]
    load = np.asarray(load_share) * args["daily_kwh"]
    rows=dispatch(pv,load,capacity=args["battery_kwh"],initial_soc_pct=args["initial_soc_pct"],
                  reserve_pct=args["reserve_pct"],efficiency=args["efficiency"],
                  max_charge_kw=args["max_charge_kw"],max_discharge_kw=args["max_discharge_kw"])
    for row, (hour, stamp, temperature, radiation, cloud) in zip(rows, observations, strict=True):
        row.update(hour=int(hour), timestamp=str(stamp), temperature_c=float(temperature),
                   irradiance_wm2=float(radiation), cloud_pct=float(cloud))
    totals={key:sum(r[key] for r in rows) for key in ("pv_kwh","demand_kwh","unmet_kwh","curtailed_kwh","direct_kwh","discharge_output_kwh","loss_kwh")}
    coverage=100*(1-totals["unmet_kwh"]/totals["demand_kwh"]) if totals["demand_kwh"] else 100
    risk="high" if coverage<85 else "moderate" if coverage<99.9 else "low"
    totals.update({"coverage_pct":coverage,"final_soc_pct":rows[-1]["battery_pct"],
                   "minimum_soc_pct":min([args["initial_soc_pct"] if args["battery_kwh"] else 0]+[r["battery_pct"] for r in rows]),
                   "shortage_hours":sum(r["unmet_kwh"] > 0 for r in rows),
                   "risk":risk,"peak_solar_kw":max(r["pv_kwh"] for r in rows),
                   "peak_demand_kw":max(r["demand_kwh"] for r in rows)})
    return {"site":site,"date":day.isoformat(),"model_version":bundle["metadata"]["version"],
            "weather_source":weather_source,"weather_warning":weather_warning,
            "target_provenance":bundle["metadata"]["target_provenance"],
            "disclaimer":"Scenario estimate with simulated targets; no measured consumption or PV production. Shortage risk describes modeled unserved energy, not a probability.",
            "summary":totals,"hourly":rows,"recommendations":recommendations(totals,rows,args)}
