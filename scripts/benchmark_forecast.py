"""Run with python -m scripts.benchmark_forecast from the repository root."""
from statistics import median
from time import perf_counter_ns

from api.schemas.forecast import ForecastRequest
from src.inference.forecast import run_forecast


def main():
    args = ForecastRequest(site="fianarantsoa", date="2025-10-01", weather_mode="cloudy",
                           profile="school", battery_kwh=16, daily_kwh=24, pv_kwp=8).model_dump()
    run_forecast(args)
    durations = []
    for i in range(40):
        scenario = args | {"pv_kwp": i / 2, "battery_kwh": i % 17, "daily_kwh": float(i + 1)}
        start = perf_counter_ns()
        run_forecast(scenario)
        durations.append((perf_counter_ns() - start) / 1e6)
    print(f"Median warm forecast, 40 system sizes, no HTTP: {median(durations):.4f} ms")

    # Exactly 1 kWh available. No solar, reserve, losses or binding power limit.
    battery = args | {"pv_kwp": 0, "battery_kwh": 1, "initial_soc_pct": 100,
                      "reserve_pct": 0, "efficiency": 1}
    missed = 0
    for wh in range(1, 101):
        result = run_forecast(battery | {"daily_kwh": 1 + wh / 1000})
        assert abs(result["summary"]["unmet_kwh"] - wh / 1000) < 1e-8
        missed += any(item["title"] == "Demand covered in this scenario" for item in result["recommendations"])
    print(f"False full-coverage messages for deficits of 1 to 100 Wh: {missed}/100")


if __name__ == "__main__":
    main()
