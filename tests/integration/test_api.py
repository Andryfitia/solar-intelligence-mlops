from fastapi.testclient import TestClient
import pytest
from api.main import app
client=TestClient(app)

def test_health_model():
    r=client.get("/health")
    assert r.status_code==200
    assert r.json()["model_ready"]
    assert client.get("/api/v1/model").status_code==200
    assert client.get("/api/v1/monitoring").status_code==200
    assert client.get("/openapi.json").status_code==200

def test_forecast_and_daily_energy():
    r=client.post("/api/v1/forecast",json={"site":"fianarantsoa","profile":"school","date":"2025-02-03","daily_kwh":24,"battery_kwh":16})
    assert r.status_code==200, r.text
    body=r.json()
    assert len(body["hourly"])==24
    assert body["summary"]["demand_kwh"]==pytest.approx(24)
    assert 0<=body["summary"]["coverage_pct"]<=100
    assert sum(x["demand_kwh"] for x in body["hourly"])==pytest.approx(24)

def test_cloudy_vs_clear():
    base={"date":"2025-02-03","pv_kwp":8,"site":"mahajanga"}
    clear=client.post("/api/v1/forecast",json=base|{"weather_mode":"clear"}).json()
    cloudy=client.post("/api/v1/forecast",json=base|{"weather_mode":"cloudy"}).json()
    assert clear["summary"]["pv_kwh"]>cloudy["summary"]["pv_kwh"]

def test_invalid_inputs():
    assert client.post("/api/v1/forecast",json={"battery_kwh":-1}).status_code==422
    assert client.post("/api/v1/forecast",json={"site":"unknown"}).status_code==422

def test_zero_solar_and_battery():
    r=client.post("/api/v1/forecast",json={"pv_kwp":0,"battery_kwh":0,"daily_kwh":8})
    assert r.status_code==200
    assert r.json()["summary"]["unmet_kwh"]==pytest.approx(8)

def test_demo():
    assert client.get("/api/v1/forecast/demo").status_code==200
