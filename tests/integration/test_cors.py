import importlib
from fastapi.testclient import TestClient

def test_explicit_static_origin(monkeypatch):
    monkeypatch.setenv("HELIO_CORS_ORIGINS","https://example-helio.hf.space")
    import api.main
    module=importlib.reload(api.main)
    client=TestClient(module.app)
    headers={"Origin":"https://example-helio.hf.space","Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type"}
    response=client.options("/api/v1/forecast",headers=headers)
    assert response.status_code==200
    assert response.headers["access-control-allow-origin"]=="https://example-helio.hf.space"
    headers["Origin"]="https://unrelated.example"
    assert client.options("/api/v1/forecast",headers=headers).status_code==400
    monkeypatch.delenv("HELIO_CORS_ORIGINS")
    importlib.reload(api.main)
