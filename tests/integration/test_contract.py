from fastapi.testclient import TestClient
from api.main import app

client=TestClient(app)

def test_response_openapi_schema():
    document=client.get("/openapi.json").json()
    assert "ForecastResponse" in document["components"]["schemas"]
    assert "HourlyForecast" in document["components"]["schemas"]

def test_out_of_range_date():
    assert client.post("/api/v1/forecast",json={"date":"9999-12-31"}).status_code==422
