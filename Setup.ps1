$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Assert-Success { if ($LASTEXITCODE -ne 0) { throw "Last command failed (exit $LASTEXITCODE)" } }
if (!(Test-Path '.venv\Scripts\python.exe')) { py -3.12 -m venv .venv; Assert-Success }
$env:PATH = "$(Join-Path $PSScriptRoot '.venv\Scripts');$env:PATH"
$env:DVC_NO_ANALYTICS = 'true'
python -m pip install -r requirements-dev.txt
Assert-Success
python -m src.ingestion.weather
Assert-Success
dvc repro
Assert-Success
python -m pytest
Assert-Success
pnpm --dir frontend install --frozen-lockfile
Assert-Success
pnpm --dir frontend build
Assert-Success
python scripts/capture_architecture.py
Assert-Success
Write-Host "HELIO is ready. Run Start.cmd." -ForegroundColor Green
