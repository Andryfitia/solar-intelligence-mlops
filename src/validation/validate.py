from __future__ import annotations

import pandas as pd
from src.common import RAW, SOURCE, config, sha256, write_json, ROOT
from src.ingestion.weather import VARIABLES

def validate(frame: pd.DataFrame):
    cfg = config()
    expected = {"site","timestamp","latitude","longitude",*VARIABLES}
    if not expected.issubset(frame):
        raise ValueError(f"Missing columns: {expected - set(frame)}")
    if frame[list(expected)].isna().any().any():
        raise ValueError("Null weather observations")
    if frame.duplicated(["site","timestamp"]).any():
        raise ValueError("Duplicate site/timestamp")
    if set(frame.site) != {site["id"] for site in cfg["sites"]}:
        raise ValueError("Unexpected site set")
    expected_times = pd.date_range(cfg["weather_start"], cfg["weather_end"] + " 23:00", freq="h")
    for site, rows in frame.groupby("site"):
        actual = pd.DatetimeIndex(pd.to_datetime(rows.timestamp).sort_values())
        if not actual.equals(expected_times):
            raise ValueError(f"{site}: missing or out-of-range hours")
    limits = {"temperature_2m":(-40,65),"shortwave_radiation":(0,1500),"cloud_cover":(0,100),"wind_speed_10m":(0,100)}
    for column, (lower, upper) in limits.items():
        if not frame[column].between(lower, upper).all():
            raise ValueError(f"{column} out of bounds")
    return {"status":"passed", "rows":int(len(frame)), "sites":int(frame.site.nunique()),
            "hours_per_site":len(expected_times), "missing":0, "duplicates":0,
            "sha256":sha256(RAW) if RAW.exists() else None}

def main():
    import json
    report = validate(pd.read_csv(RAW))
    metadata = json.loads(SOURCE.read_text(encoding="utf-8"))
    if metadata["sha256"] != report["sha256"]:
        raise ValueError("Weather archive integrity check failed")
    write_json(ROOT/"reports/metrics/data-quality.json", report)
    print(report)

if __name__ == "__main__":
    main()
