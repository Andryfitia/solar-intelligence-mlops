"""Download and freeze real hourly weather reanalysis for Madagascar."""
from __future__ import annotations

import argparse
import time
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd
from src.common import RAW, SOURCE, config, sha256, write_json

VARIABLES = ("temperature_2m", "shortwave_radiation", "cloud_cover", "wind_speed_10m")
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
FORECAST = "https://api.open-meteo.com/v1/forecast"

def request_weather(site, start, end, *, historical=True, timeout=45):
    url = (ARCHIVE if historical else FORECAST) + "?" + urlencode({
        "latitude": site["latitude"], "longitude": site["longitude"],
        "start_date": start, "end_date": end, "hourly": ",".join(VARIABLES),
        "timezone": config()["timezone"], "wind_speed_unit": "ms",
        **({"models": "era5"} if historical else {}),
    })
    import json
    with urlopen(url, timeout=timeout) as result:
        payload = json.load(result)
    hourly = payload["hourly"]
    frame = pd.DataFrame(hourly).rename(columns={"time":"timestamp"})
    frame.insert(0, "site", site["id"])
    frame["latitude"] = site["latitude"]
    frame["longitude"] = site["longitude"]
    return frame, url

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if RAW.exists() and SOURCE.exists() and not args.force:
        print(f"Using frozen archive {RAW.name}")
        return
    cfg = config()
    frames, urls = [], []
    for site in cfg["sites"]:
        for attempt in range(3):
            try:
                frame, url = request_weather(site, cfg["weather_start"], cfg["weather_end"])
                if frame[list(VARIABLES)].isna().any().any():
                    raise ValueError("Missing weather values")
                frames.append(frame)
                urls.append(url)
                print(f"{site['name']}: {len(frame):,} weather rows", flush=True)
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    df = pd.concat(frames, ignore_index=True).sort_values(["site","timestamp"])
    RAW.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW, index=False, float_format="%.4f", compression={"method":"gzip","mtime":0})
    write_json(SOURCE, {
        "provider": "Open-Meteo Historical Weather API",
        "dataset": "ERA5 reanalysis, historical meteorological model estimates",
        "license": "CC BY 4.0 (weather data)",
        "attribution": "Weather data by Open-Meteo, ERA5 reanalysis by ECMWF/Copernicus.",
        "documentation": "https://open-meteo.com/en/docs/historical-weather-api",
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "start": cfg["weather_start"], "end": cfg["weather_end"],
        "timezone": cfg["timezone"], "rows": int(len(df)), "variables": list(VARIABLES),
        "units": {"temperature_2m":"degrees C","shortwave_radiation":"W/m2","cloud_cover":"percent","wind_speed_10m":"m/s"},
        "urls": urls, "sha256": sha256(RAW),
        "labels": "PV and electricity demand are simulated in the next pipeline stage. No measured energy targets.",
    })
    print(f"Frozen dataset: {len(df):,} rows, {RAW.stat().st_size:,} bytes")

if __name__ == "__main__":
    main()
