FROM node:24-bookworm-slim AS frontend-build
WORKDIR /ui
RUN npm install -g pnpm@12.6.0
COPY frontend/package.json frontend/pnpm-lock.yaml frontend/pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile
COPY frontend/ ./
RUN pnpm build

FROM python:3.12-slim AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
RUN useradd -m -u 1000 helio
WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY --chown=helio:helio api/ api/
COPY --chown=helio:helio src/ src/
COPY --chown=helio:helio configs/ configs/
COPY --chown=helio:helio models/production/model.joblib models/production/model.joblib
COPY --chown=helio:helio reports/metrics/evaluation.json reports/metrics/evaluation.json
COPY --chown=helio:helio reports/metrics/drift.json reports/metrics/drift.json
COPY --from=frontend-build --chown=helio:helio /ui/dist /app/frontend/dist
USER helio
EXPOSE 7860
HEALTHCHECK --interval=30s --timeout=5s --start-period=35s CMD ["python","-c","import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT','7860') + '/health', timeout=4)"]
CMD ["sh","-c","exec python -m uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
