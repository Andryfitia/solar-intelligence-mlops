@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run Setup.ps1 first.
  pause
  exit /b 1
)
echo HELIO dashboard: http://127.0.0.1:8000
echo API documentation: http://127.0.0.1:8000/docs
".venv\Scripts\python.exe" -m uvicorn api.main:app --host 127.0.0.1 --port 8000
pause
