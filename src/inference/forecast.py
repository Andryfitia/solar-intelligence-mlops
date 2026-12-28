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
from src.inference.battery import dispatch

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

def recommendations(metrics, rows, args):
    advice=[]
    if metrics["unmet_kwh"]>0.05:
        advice.append({"level":"warning","title":"Plan for unserved energy",
            "detail":f"The simulation leaves {metrics['unmet_kwh']:.1f} kWh unserved. Reduce non-essential demand or schedule a backup supply; use a qualified installer for sizing decisions."})
        deficit_hours=[r["hour"] for r in rows if r["unmet_kwh"]>0.001]
        if deficit_hours:
            advice.append({"level":"warning","title":"Shift flexible loads","detail":f"Shortfall occurs during {len(deficit_hours)} hour(s). Move discretionary activities toward hours with surplus solar energy."})
    else:
        advice.append({"level":"good","title":"Demand covered in this scenario","detail":"The modeled PV and battery supply the chosen daily demand. Actual conditions may differ."})
    if metrics["curtailed_kwh"]>max(0.3,metrics["pv_kwh"]*0.08):
        advice.append({"level":"info","title":"Use available solar surplus","detail":f"About {metrics['curtailed_kwh']:.1f} kWh is curtailed. Schedule flexible loads during solar production hours before considering added storage."})
    if metrics["final_soc_pct"]<args["reserve_pct"]+5 and args["battery_kwh"]>0:
        advice.append({"level":"warning","title":"Battery reserve is low","detail":"Battery state of charge is close to the selected reserve at the end of the modeled day. Preserve critical loads and compare a lower-demand or greater-storage scenario."})
    advice.append({"level":"info","title":"Compare weather scenarios","detail":"Use cloudy and clear conditions to explore sensitivity. Forecasts use simulated energy targets, so results are for planning and education."})
    return advice

def run_forecast(args):
    cfg=config()
    site=next(s for s in cfg["sites"] if s["id"]==args["site"])
    bundle=artifact()
    day=args["date"]
    weather,weather_source,weather_warning=get_weather(site,day,args["weather_mode"],bundle)
    load_features=profile_features(weather,args["profile"])
    with threadpool_limits(limits=2):
        solar_rate=np.clip(bundle["solar"].predict(weather[FEATURES]),0,1.25)
        load_share=np.maximum(0,bundle["demand"].predict(load_features[LOAD_FEATURES]))
    solar_rate=np.where(weather.shortwave_radiation.to_numpy()<=1,0,solar_rate)
    load_share=load_share/load_share.sum() if load_share.sum()>0 else np.ones(24)/24
    pv=solar_rate*args["pv_kwp"]
    load=load_share*args["daily_kwh"]
    rows=dispatch(pv,load,capacity=args["battery_kwh"],initial_soc_pct=args["initial_soc_pct"],
                  reserve_pct=args["reserve_pct"],efficiency=args["efficiency"],
                  max_charge_kw=args["max_charge_kw"],max_discharge_kw=args["max_discharge_kw"])
    for i,row in enumerate(rows):
        row.update({"hour":int(weather.iloc[i].hour),"timestamp":str(weather.iloc[i].timestamp),
                    "temperature_c":float(weather.iloc[i].temperature_2m),
                    "irradiance_wm2":float(weather.iloc[i].shortwave_radiation),
                    "cloud_pct":float(weather.iloc[i].cloud_cover)})
    totals={key:sum(r[key] for r in rows) for key in ("pv_kwh","demand_kwh","unmet_kwh","curtailed_kwh","direct_kwh","discharge_output_kwh","loss_kwh")}
    coverage=100*(1-totals["unmet_kwh"]/totals["demand_kwh"]) if totals["demand_kwh"] else 100
    risk="high" if coverage<85 else "moderate" if coverage<99.9 else "low"
    totals.update({"coverage_pct":coverage,"final_soc_pct":rows[-1]["battery_pct"],
                   "minimum_soc_pct":min([args["initial_soc_pct"] if args["battery_kwh"] else 0]+[r["battery_pct"] for r in rows]),
                   "shortage_hours":sum(r["unmet_kwh"]>0.001 for r in rows),
                   "risk":risk,"peak_solar_kw":max(r["pv_kwh"] for r in rows),
                   "peak_demand_kw":max(r["demand_kwh"] for r in rows)})
    return {"site":site,"date":day.isoformat(),"model_version":bundle["metadata"]["version"],
            "weather_source":weather_source,"weather_warning":weather_warning,
            "target_provenance":bundle["metadata"]["target_provenance"],
            "disclaimer":"Scenario estimate with simulated targets; no measured consumption or PV production. Shortage risk describes modeled unserved energy, not a probability.",
            "summary":totals,"hourly":rows,"recommendations":recommendations(totals,rows,args)}
