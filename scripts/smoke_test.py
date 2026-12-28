from __future__ import annotations
import argparse,json,urllib.request

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--url",default="http://127.0.0.1:8000")
    args=p.parse_args(); base=args.url.rstrip("/")
    def get(path):
        with urllib.request.urlopen(base+path,timeout=20) as r: return r.read()
    health=json.loads(get("/health")); assert health["model_ready"]
    assert b"HELIO" in get("/")
    assert b"Swagger" in get("/docs") or b"swagger" in get("/docs")
    payload={"site":"antananarivo","profile":"school","daily_kwh":24,"pv_kwp":8,"battery_kwh":16}
    request=urllib.request.Request(base+"/api/v1/forecast",json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request,timeout=40) as response:
        data=json.load(response)
    assert len(data["hourly"])==24
    assert abs(data["summary"]["demand_kwh"]-24)<1e-6
    print("PASS health, dashboard, docs, forecast")
    print("Model:",health["model_version"])
    print("Summary:",json.dumps(data["summary"],indent=2))

if __name__=="__main__":
    main()
