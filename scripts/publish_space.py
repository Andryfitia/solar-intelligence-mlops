"""Publish an allowlisted, deployment-ready copy to the authenticated Hugging Face account."""
from __future__ import annotations

import argparse
import json
import time
import shutil
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

from huggingface_hub import HfApi, get_token
from huggingface_hub.utils import filter_repo_objects, HfHubHTTPError

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md","Dockerfile","requirements.txt","models/production/model.joblib",
    "reports/metrics/evaluation.json","reports/metrics/drift.json","frontend/pnpm-lock.yaml",
    "frontend/pnpm-workspace.yaml","frontend/index.html","frontend/src/main.tsx",
    "api/main.py","src/common.py","configs/project.json",
]
ALLOW = [
    "README.md","Dockerfile","requirements.txt","requirements-dev.txt","requirements-monitoring.txt",
    ".dockerignore",".gitattributes","pyproject.toml","dvc.yaml","dvc.lock",".dvc/config",".dvc/.gitignore",".dvcignore",
    "api/*.py","api/**/*.py","src/*.py","src/**/*.py","monitoring/*.py","monitoring/**/*.py","configs/*.json",
    "frontend/package.json","frontend/pnpm-lock.yaml","frontend/index.html","frontend/tsconfig.json","frontend/vite.config.ts",
    "frontend/src/**","frontend/public/**","frontend/pnpm-workspace.yaml","models/production/model.joblib",
    "reports/metrics/*.json","reports/metrics/*holdout.csv","reports/figures/*.png","docs/**","tests/*.py","tests/**/*.py",
    "data/raw/weather.csv.gz","data/raw/weather-source.json","scripts/*.py","pipelines/README.md",
]
IGNORE = ["**/__pycache__/**","**/*.pyc","**/.idea/**","**/.env*","**/node_modules/**","**/.venv/**","**/*.db"]

def check_manifest():
    missing=[p for p in REQUIRED if not (ROOT/p).is_file()]
    if missing:
        raise SystemExit("Build/train before publication. Missing files: "+", ".join(missing))
    # Enumerate only the directories the allowlist may publish.
    candidates=[]
    for name in ("api","src","monitoring","configs","frontend/src","frontend/public","models/production","reports/metrics","reports/figures","docs","tests","data/raw","scripts","pipelines",".dvc"):
        candidates.extend(str(p.relative_to(ROOT)).replace("\\","/") for p in (ROOT/name).rglob("*") if p.is_file())
    candidates.extend(REQUIRED)
    candidates.extend(["frontend/package.json","frontend/tsconfig.json","frontend/vite.config.ts","requirements-dev.txt","requirements-monitoring.txt","dvc.yaml","dvc.lock",".dvcignore",".dockerignore",".gitattributes","pyproject.toml"])
    selected=set(filter_repo_objects(candidates,allow_patterns=ALLOW,ignore_patterns=IGNORE))
    if not set(REQUIRED).issubset(selected):
        raise SystemExit("Publication allowlist is incomplete: "+", ".join(set(REQUIRED)-selected))
    print(f"Deployment manifest verified ({len(selected)} files). No local environment or credentials included.")
    return sorted(selected)

def verify_public(base):
    base=base.rstrip("/")
    with urlopen(base+"/health",timeout=25) as response:
        health=json.load(response)
    if not health.get("model_ready"):
        raise RuntimeError("Model is not ready")
    with urlopen(base+"/",timeout=25) as response:
        assert b"HELIO" in response.read()
    request=Request(base+"/api/v1/forecast",data=b'{"site":"antananarivo","daily_kwh":8}',headers={"Content-Type":"application/json"})
    with urlopen(request,timeout=30) as response:
        prediction=json.load(response)
    assert len(prediction["hourly"])==24
    print("Verified public dashboard, model health and prediction endpoint.")
    print("Dashboard:",base)
    print("API:",base+"/docs")

def wait_for_running(api,repo,minutes):
    end=time.monotonic()+minutes*60
    previous=None
    while time.monotonic()<end:
        try:
            runtime=api.get_space_runtime(repo)
            stage=getattr(runtime.stage,"value",str(runtime.stage))
            if stage!=previous:
                print("Space status:",stage,flush=True)
                previous=stage
            if stage=="RUNNING":
                info=api.space_info(repo)
                if info.host:
                    base=info.host if info.host.startswith("https://") else "https://"+info.host
                    verify_public(base)
                    return
            if stage in {"BUILD_ERROR","RUNTIME_ERROR","CONFIG_ERROR"}:
                raise SystemExit("Space reported "+stage+". Inspect its build/runtime logs at https://huggingface.co/spaces/"+repo)
        except SystemExit:
            raise
        except Exception as exc:
            print("Waiting for availability:",type(exc).__name__,flush=True)
        time.sleep(15)
    print("Build is still pending. Open https://huggingface.co/spaces/"+repo+" and check the status.")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",help="Space repository, e.g. username/helio-solar-intelligence. Defaults to your account.")
    parser.add_argument("--wait-minutes",type=int,default=15,help="Wait for Space to run. Use 0 to return immediately after upload.")
    parser.add_argument("--dry-run",action="store_true",help="Validate publication contents without accessing the account.")
    args=parser.parse_args()
    selected=check_manifest()
    if args.dry_run:
        return
    if not get_token():
        raise SystemExit("Sign in first with: .venv\\Scripts\\hf.exe auth login")
    api=HfApi()
    account=api.whoami()["name"]
    repo=args.repo or f"{account}/helio-solar-intelligence"
    print(f"Publishing HELIO to public Docker Space {repo}")
    try:
        api.create_repo(repo_id=repo,repo_type="space",space_sdk="docker",private=False,exist_ok=True)
    except HfHubHTTPError as exc:
        if exc.response is not None and exc.response.status_code == 402:
            raise SystemExit("Hugging Face requires an eligible paid plan for Docker Spaces. Use the free option in docs/runbooks/free-deployment.md or subscribe voluntarily before retrying.") from None
        raise
    info=api.space_info(repo)
    if info.private:
        raise SystemExit("This Space is private. Change its visibility to public in Space Settings before submitting.")
    url="https://huggingface.co/spaces/"+repo
    cache=ROOT/".cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="helio-release-",dir=cache) as folder:
        stage=Path(folder)
        for relative in selected:
            target=stage/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(ROOT/relative,target)
        # Only the staged Docker Space needs SDK configuration.
        (stage / "README.md").write_text(
            "---\ntitle: HELIO Solar Intelligence\nsdk: docker\napp_port: 7860\n---\n\n"
            "# HELIO\n\n"
            "[Français](https://github.com/Andryfitia/solar-intelligence-mlops) · "
            "[English](https://github.com/Andryfitia/solar-intelligence-mlops/blob/main/README.en.md)\n",
            encoding="utf-8",
        )
        result=api.upload_folder(repo_id=repo,repo_type="space",folder_path=str(stage),
                                 commit_message="Deploy HELIO solar intelligence MLOps")
    print(result)
    print("Build status:",url)
    if args.wait_minutes>0:
        wait_for_running(api,repo,args.wait_minutes)

if __name__=="__main__":
    main()
