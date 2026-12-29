"""Check the advice against known energy balances, independently of model error."""
from fastapi.testclient import TestClient
import pytest

from api.main import app
from api.schemas.forecast import ForecastRequest
from src.inference import forecast

client = TestClient(app)
BASE = dict(date="2025-10-01", site="fianarantsoa", profile="school", weather_mode="cloudy")


def predict(**changes):
    response = client.post("/api/v1/forecast", json=BASE | changes)
    assert response.status_code == 200
    return response.json()


@pytest.mark.parametrize("wh", [0, 0.5, 1, 20, 49, 50, 51, 100])
def test_small_shortfall_and_no_solar(wh):
    result = predict(pv_kwp=0, battery_kwh=1, initial_soc_pct=100, reserve_pct=0,
                     efficiency=1, daily_kwh=1 + wh / 1000)
    summary = result["summary"]
    assert summary["unmet_kwh"] == pytest.approx(wh / 1000, abs=1e-9)
    assert summary["shortage_hours"] == sum(row["unmet_kwh"] > 0 for row in result["hourly"])
    assert bool(summary["shortage_hours"]) == bool(wh)
    advice = result["recommendations"]
    assert advice[0]["level"] == ("warning" if wh else "good")
    assert all(item["title"] != "Shift flexible loads" for item in advice)
    if wh == 20:
        assert "20.0 Wh" in advice[0]["detail"]


def test_shift_respects_both_hourly_limits():
    result = predict(pv_kwp=18, battery_kwh=0, daily_kwh=8)
    rows = result["hourly"]
    shift, = [item["shift"] for item in result["recommendations"] if item.get("shift")]
    shortage = rows[shift["from_hour"]]["unmet_kwh"]
    spare = rows[shift["to_hour"]]["curtailed_kwh"]
    assert shortage == max(row["unmet_kwh"] for row in rows)
    assert spare == max(row["curtailed_kwh"] for row in rows)
    assert 0 < shift["kwh"] <= min(shortage, spare)
    assert min(shortage, spare) - shift["kwh"] < 0.001
    assert shift["from_hour"] != shift["to_hour"]


def test_cached_rates_do_not_share_user_results():
    forecast._historical.cache_clear()
    args = ForecastRequest(**BASE).model_dump()
    first = forecast.run_forecast(args)
    first["hourly"][0]["temperature_c"] = -999
    second = forecast.run_forecast(args | {"pv_kwp": 0, "daily_kwh": 12, "battery_kwh": 0})
    assert forecast._historical.cache_info().hits == 1
    assert second["hourly"][0]["temperature_c"] != -999
    assert second["summary"]["unmet_kwh"] == pytest.approx(12)
    for change in ({"profile": "business"}, {"site": "toliara"}, {"weather_mode": "clear"},
                   {"date": args["date"].replace(day=2)}):
        forecast.run_forecast(args | change)
    assert forecast._historical.cache_info().misses == 5


def test_live_weather_retries_after_fallback(monkeypatch):
    calls = []

    def unavailable(*args, **kwargs):
        calls.append(1)
        raise TimeoutError()

    monkeypatch.setattr(forecast, "request_weather", unavailable)
    for _ in range(2):
        assert predict(weather_mode="live")["weather_warning"]
    assert len(calls) == 2


def test_storage_advice_can_be_replayed_on_the_api():
    inputs = dict(pv_kwp=18, battery_kwh=0, daily_kwh=8)
    original = predict(**inputs)
    storage, = [item["storage"] for item in original["recommendations"] if item.get("storage")]
    assert storage["initial_soc_pct"] == 15
    replay = predict(**(inputs | {"battery_kwh": storage["capacity_kwh"],
                                  "initial_soc_pct": storage["initial_soc_pct"]}))
    unmet = replay["summary"]["unmet_kwh"]
    assert unmet == pytest.approx(storage["remaining_kwh"])
    assert original["summary"]["unmet_kwh"] - unmet == pytest.approx(storage["avoided_kwh"])
    assert replay["summary"]["pv_kwh"] == original["summary"]["pv_kwh"]
    assert not any(item.get("storage") for item in replay["recommendations"])


def test_no_spare_solar_means_no_storage_advice():
    result = predict(pv_kwp=0, battery_kwh=1, daily_kwh=8)
    assert not any(item.get("storage") for item in result["recommendations"])
