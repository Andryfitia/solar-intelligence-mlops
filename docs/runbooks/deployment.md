# Deployment in two steps

## GitHub

Use PyCharm's Git interface to review and commit all visible project files. The public GitHub repository is already configured as origin.

```powershell
git status --short
git add --all
git diff --cached --stat
git commit -m "Build HELIO end-to-end solar intelligence MLOps"
git push origin main
```

Never commit the local virtual environment, IDE files, credentials, node_modules or the local MLflow database. GitHub Actions will reproduce the DVC pipeline, run tests, build the frontend and smoke-test the Docker image.

## Hugging Face Spaces

Use a Hugging Face account and a write-capable access token. Do not place it in a tracked project file or paste it into chat.

From the Helio root:

```powershell
.\.venv\Scripts\hf.exe auth login
.\.venv\Scripts\python.exe scripts\publish_space.py
```

Choose browser login or use a write-capable access token from https://huggingface.co/settings/tokens. The publishing script creates a public Docker Space named helio-solar-intelligence under your authenticated account and uploads only allowlisted project files. The script polls the Space build for up to 15 minutes and, once running, verifies the public dashboard, health check and forecast API. It also adds the Space page to the local README. If the build takes longer, open the Space page printed by the script and wait for Running. The container exposes port 7860. The root is the React dashboard; /docs is Swagger UI; /health checks serving readiness. To pick another repository, pass --repo YOUR_ACCOUNT/YOUR_SPACE.

Official Docker Spaces docs: https://huggingface.co/docs/hub/spaces-sdks-docker

After deployment, paste the Space URL into README.md and push that update to GitHub. Use the direct app URL from Hugging Face to verify:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_test.py --url https://YOUR-ACCOUNT-helio-solar-intelligence.hf.space
```

Public free Spaces can sleep and take time to restart. The local prediction model does not require an external MLflow or DVC server.
