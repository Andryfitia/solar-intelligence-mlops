from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "project.json"
RAW = ROOT / "data" / "raw" / "weather.csv.gz"
SOURCE = ROOT / "data" / "raw" / "weather-source.json"
PROCESSED = ROOT / "data" / "processed"
MODEL = ROOT / "models" / "production" / "model.joblib"
METRICS = ROOT / "reports" / "metrics" / "evaluation.json"
DRIFT = ROOT / "reports" / "metrics" / "drift.json"

def config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))

def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")

def sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1048576), b""):
            digest.update(chunk)
    return digest.hexdigest()
