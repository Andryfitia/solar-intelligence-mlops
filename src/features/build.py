from __future__ import annotations

import numpy as np
import pandas as pd
from src.common import RAW, PROCESSED, config

WEATHER = ["temperature_2m","shortwave_radiation","cloud_cover","wind_speed_10m"]
FEATURES = ["latitude","longitude",*WEATHER,"hour_sin","hour_cos","season_sin","season_cos","weekend"]
PROFILE_IDS = ["household","school","business","community"]
LOAD_FEATURES = FEATURES + [f"profile_{p}" for p in PROFILE_IDS]

def features(frame):
    f = frame.copy()
    t = pd.to_datetime(f["timestamp"])
    f["hour"] = t.dt.hour
    f["date"] = t.dt.strftime("%Y-%m-%d")
    f["month"] = t.dt.month
    f["hour_sin"] = np.sin(2*np.pi*t.dt.hour/24)
    f["hour_cos"] = np.cos(2*np.pi*t.dt.hour/24)
    f["season_sin"] = np.sin(2*np.pi*t.dt.dayofyear/365.25)
    f["season_cos"] = np.cos(2*np.pi*t.dt.dayofyear/365.25)
    f["weekend"] = (t.dt.dayofweek >= 5).astype(int)
    return f

def profile_features(frame, profile):
    f = frame.copy()
    for p in PROFILE_IDS:
        f[f"profile_{p}"] = int(p == profile)
    return f

def physical_pv(frame):
    radiation = frame["shortwave_radiation"].to_numpy(dtype=float)
    ambient = frame["temperature_2m"].to_numpy(dtype=float)
    wind = frame["wind_speed_10m"].to_numpy(dtype=float)
    cell_temp = ambient + radiation*0.026/(1+0.12*wind)
    return np.clip((radiation/1000)*0.82*(1-0.004*(cell_temp-25)), 0, 1.25)

def profile_weight(hour, weekend, temp, profile):
    def bump(center, width):
        return np.exp(-0.5*((hour-center)/width)**2)
    if profile == "household":
        return 0.22+0.65*bump(7,1.9)+1.05*bump(19,2.2)+0.13*bump(12,3)
    if profile == "school":
        return 0.08+(0.95*bump(9,2)+0.74*bump(14,2.2))*np.where(weekend,0.3,1.0)
    if profile == "business":
        return 0.12+(0.9*bump(11,3)+0.82*bump(16,3))*np.where(weekend,0.65,1.0)
    return 0.3+0.6*bump(10,3)+0.72*bump(18,3)+0.12*np.maximum(temp-25,0)/10

def build():
    cfg = config()
    rng = np.random.default_rng(cfg["seed"])
    frame = features(pd.read_csv(RAW))
    radiation = frame.shortwave_radiation.to_numpy()
    # Transparent simulation, not metered power: modest random plant variation.
    pv = physical_pv(frame)*rng.normal(1.0, 0.035, len(frame))
    frame["pv_per_kwp"] = np.where(radiation <= 1, 0, np.clip(pv, 0, 1.25))
    frame["split"] = np.select([frame.date >= cfg["test_start"],frame.date >= cfg["validation_start"]],["test","validation"],default="train")
    profiles = []
    for profile in PROFILE_IDS:
        f = profile_features(frame, profile)
        weight = profile_weight(f.hour.to_numpy(),f.weekend.to_numpy(),f.temperature_2m.to_numpy(),profile)
        weight = np.maximum(0.009, weight*rng.lognormal(0,0.13,len(f)))
        f["profile"] = profile
        f["weight"] = weight
        # The daily consumption setting is an explicit external scenario input.
        f["load_fraction"] = f.weight/f.groupby(["site","date"]).weight.transform("sum")
        profiles.append(f[["site","timestamp","date","hour","month","split","profile",*LOAD_FEATURES,"load_fraction"]])
    PROCESSED.mkdir(parents=True, exist_ok=True)
    frame[["site","timestamp","date","hour","month","split",*FEATURES,"pv_per_kwp"]].to_parquet(PROCESSED/"solar.parquet",index=False)
    pd.concat(profiles,ignore_index=True).to_parquet(PROCESSED/"demand.parquet",index=False)
    print(f"Built {len(frame):,} solar rows; {sum(map(len,profiles)):,} demand rows")

if __name__ == "__main__":
    build()
