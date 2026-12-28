@echo off
cd /d "%~dp0"
".venv\Scripts\mlflow.exe" ui --backend-store-uri sqlite:///helio-mlflow.db --host 127.0.0.1 --port 5000
pause
