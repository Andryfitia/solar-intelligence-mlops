"""Publish HELIO's free static dashboard connected to an existing public API."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from huggingface_hub import HfApi, get_token

ROOT=Path(__file__).resolve().parents[1]
GITHUB="https://github.com/Andryfitia/solar-intelligence-mlops"

def validate_url(value):
    parsed=urlsplit(value)
    if parsed.scheme!="https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ("","/"):
        raise SystemExit("Use the public HTTPS base URL, e.g. https://your-service.onrender.com")
    return value.rstrip("/")

def check_backend(base,origin):
    print("Checking public API (a sleeping free service can take a minute)...",flush=True)
    with urlopen(base+"/health",timeout=120) as response:
        health=json.load(response)
    if not health.get("model_ready"):
        raise SystemExit("Backend model is not ready")
    request=Request(base+"/api/v1/forecast",method="OPTIONS",headers={"Origin":origin,"Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type"})
    try:
        with urlopen(request,timeout=30) as response:
            if response.headers.get("Access-Control-Allow-Origin") != origin:
                raise ValueError("CORS origin not authorized")
    except (HTTPError,ValueError) as exc:
        raise SystemExit(f"Set HELIO_CORS_ORIGINS={origin} on your backend, then redeploy.") from exc
    request=Request(base+"/api/v1/forecast",data=b'{"site":"antananarivo","daily_kwh":8}',headers={"Content-Type":"application/json","Origin":origin})
    with urlopen(request,timeout=45) as response:
        data=json.load(response)
        if response.headers.get("Access-Control-Allow-Origin") != origin:
            raise SystemExit("Unexpected CORS origin")
    if len(data["hourly"])!=24:
        raise SystemExit("Backend returned an invalid forecast")
    print("API and browser CORS preflight verified. Model",health["model_version"])

def build_frontend(base,stage):
    pnpm=shutil.which("pnpm.cmd") or shutil.which("pnpm.exe") or shutil.which("pnpm")
    if not pnpm:
        raise SystemExit("pnpm is unavailable")
    env=os.environ.copy()
    env["VITE_API_BASE_URL"]=base
    subprocess.run([pnpm,"--dir","frontend","exec","tsc","--noEmit"],cwd=ROOT,env=env,check=True)
    subprocess.run([pnpm,"--dir","frontend","exec","vite","build","--outDir",str(stage),"--emptyOutDir"],cwd=ROOT,env=env,check=True)
    if not (stage/"index.html").is_file():
        raise SystemExit("Static frontend build failed")
    if not any(base in p.read_text(encoding="utf-8") for p in (stage/"assets").glob("*.js")):
        raise SystemExit("Compiled API URL not found")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--api-url",required=True,help="Public HTTPS URL of the deployed FastAPI service")
    p.add_argument("--repo",help="Public Static Space repository ID. Defaults to current account/helio-solar-intelligence.")
    p.add_argument("--dry-run",action="store_true",help="Build and validate only. No upload.")
    args=p.parse_args()
    base=validate_url(args.api_url)
    cache=ROOT/".cache"
    cache.mkdir(exist_ok=True)
    if args.dry_run:
        with tempfile.TemporaryDirectory(prefix="helio-static-",dir=cache) as folder:
            build_frontend(base,Path(folder))
        print("Static dashboard build verified. No files published.")
        return
    if not get_token():
        raise SystemExit("Authenticate first with .venv\\Scripts\\hf.exe auth login")
    api=HfApi()
    repo=args.repo or f"{api.whoami()['name']}/helio-solar-intelligence"
    parts=repo.split("/")
    if len(parts)!=2:
        raise SystemExit("Space repo must be account/name")
    origin=f"https://{parts[0].lower()}-{parts[1].lower()}.static.hf.space"
    if not os.environ.get("GITHUB_ACTIONS"):
        api.create_repo(repo_id=repo,repo_type="space",space_sdk="static",private=False,exist_ok=True)
    info=api.space_info(repo)
    if info.private or info.sdk not in ("static",None):
        raise SystemExit("Existing Space must be public and use the Static SDK.")
    host=info.host or origin
    if not host.startswith("https://"):
        host="https://"+host
    check_backend(base,host.rstrip("/"))
    with tempfile.TemporaryDirectory(prefix="helio-static-",dir=cache) as folder:
        stage=Path(folder)
        build_frontend(base,stage)
        (stage/"README.md").write_text(
            "---\ntitle: HELIO Solar Intelligence\nemoji: ☀️\ncolorFrom: green\ncolorTo: yellow\nsdk: static\napp_file: index.html\npinned: false\n---\n\n"
            "# HELIO — Solar Intelligence MLOps\n\n"
            f"[Fran\u00e7ais]({GITHUB}) | [English]({GITHUB}/blob/main/README.en.md)\n\n"
            "HELIO simule la production solaire et la demande \u00e0 partir de donn\u00e9es ERA5 ou de pr\u00e9visions Open-Meteo.\n\n"
            "A public React dashboard connected to the FastAPI inference service hosted on Render.\n\n"
            f"- [Source and model pipeline]({GITHUB})\n- [Live REST API]({base}/docs)\n"
            "\nWeather comes from ERA5 or Open-Meteo forecasts. Electrical targets are simulated for this academic pilot.\n",
            encoding="utf-8")
        # Spaces injects its own scripts. Match the hashed Vite assets instead.
        assets = [f"/assets/{p.name}".encode() for p in (stage/"assets").iterdir()
                  if p.suffix in {".js", ".css"} and p.name.startswith("index-")]
        if not assets:
            raise SystemExit("Missing Vite entry assets")
        revision = os.environ.get("GITHUB_SHA")
        if revision:
            with (stage/"README.md").open("a", encoding="utf-8") as readme:
                readme.write(f"\n[Source revision {revision[:7]}]({GITHUB}/commit/{revision})\n")
        api.upload_folder(repo_id=repo,repo_type="space",folder_path=str(stage),commit_message="Publish HELIO dashboard with live REST API")
    space="https://huggingface.co/spaces/"+repo
    print("Space page:",space)
    verified=False
    for _ in range(24):
        try:
            with urlopen(host.rstrip("/")+"/",timeout=20) as response:
                html=response.read()
                if all(asset in html for asset in assets):
                    verified=True
                    break
        except (HTTPError,URLError,TimeoutError):
            pass
        time.sleep(5)
    if not verified:
        raise SystemExit("Space did not serve the uploaded index in time")
    if os.environ.get("GITHUB_ACTIONS"):
        print("Verified deployed dashboard:",host)
        return
    readme=ROOT/"README.md"
    lines=readme.read_text(encoding="utf-8").splitlines()
    lines=[f"**Live deployment:** [HELIO on Hugging Face Spaces]({space})\n\n**Public API:** [Swagger documentation]({base}/docs)" if line.startswith("**Live deployment:**") else line for line in lines if not line.startswith("**Public API:**")]
    readme.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("Public HELIO dashboard verified:",host)
    print("Public API:",base+"/docs")
    print("Commit and push README.md to GitHub.")

if __name__=="__main__":
    main()
