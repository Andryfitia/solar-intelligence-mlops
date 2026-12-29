"""Compare storage options for the 120 fixed scenarios described in the READMEs."""
from statistics import median
from time import perf_counter_ns

from api.schemas.forecast import ForecastRequest
from src.common import config
from src.inference.battery import storage_comparison
from src.inference.forecast import run_forecast


def main():
    cfg = config()
    durations = []
    searches = []
    for mode in ("cloudy", "typical", "clear"):
        for installed in (False, True):
            before, after, count = 0.0, 0.0, 0
            for site in cfg["sites"]:
                for profile in cfg["profiles"]:
                    args = ForecastRequest(
                        site=site["id"], profile=profile["id"], date="2025-10-01",
                        weather_mode=mode, daily_kwh=profile["daily_kwh"], pv_kwp=profile["pv_kwp"],
                        battery_kwh=profile["battery_kwh"] if installed else 0,
                    ).model_dump()
                    result = run_forecast(args)
                    deficit = result["summary"]["unmet_kwh"]
                    start = perf_counter_ns()
                    candidate = storage_comparison(result["hourly"], args)
                    durations.append((perf_counter_ns() - start) / 1e6)
                    before += deficit
                    if candidate:
                        searches.append(durations[-1])
                        count += 1
                        trial = args | {"battery_kwh": candidate["capacity_kwh"],
                                        "initial_soc_pct": candidate["initial_soc_pct"]}
                        replay = run_forecast(trial)["summary"]["unmet_kwh"]
                        assert abs(replay - candidate["remaining_kwh"]) < 1e-8
                        assert replay < deficit
                        after += replay
                    else:
                        after += deficit
            print(mode, "default" if installed else "none", count, f"{before:.3f}", f"{after:.3f}")
    if searches:
        print(f"Median time for {len(searches)} proposed alternatives: {median(searches):.4f} ms")
    print(f"Median comparison time over {len(durations)} scenarios: {median(durations):.4f} ms")


if __name__ == "__main__":
    main()
