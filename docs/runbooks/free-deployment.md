# Free hosting option

Hugging Face now requires a paid plan for Docker and Gradio Spaces on CPU Basic. Static Spaces remain free.

The complete HELIO application and its REST API can be deployed on Render using the existing Dockerfile (free plan, subject to availability and account restrictions). A separately built copy of the React dashboard is published to a Hugging Face Static Space and calls the Render API over HTTPS. This preserves the real FastAPI inference and Hugging Face presentation link.

## 1. Publish the updated GitHub commit

```powershell
git add --all
git commit -m "Support free split deployment on Render and Hugging Face"
git push origin main
```

## 2. Deploy Docker on Render

Visit https://dashboard.render.com/ and sign in with your GitHub account.

Create a **Web Service** from Andryfitia/solar-intelligence-mlops. Select **Docker**, branch main, root directory blank, instance type **Free**. Set these environment variables:

- PORT = 7860
- HELIO_CORS_ORIGINS = https://anf001-helio-solar-intelligence.hf.space,https://anf001-helio-solar-intelligence.static.hf.space

The existing Dockerfile builds the React dashboard and serves it and the FastAPI model. Set health check path to /health. You can also import render.yaml as a Blueprint, checking that the selected plan is Free. No paid hardware is required for this route.

Wait for Live and copy the exact public HTTPS URL. Verify /health and /docs. Render's free service can sleep after inactivity, so open it before the presentation.

## 3. Publish the dashboard to Hugging Face Static Spaces

You already authenticated to Hugging Face. From the Helio project root:

```powershell
.\.venv\Scripts\python.exe scripts\publish_static_space.py --api-url https://YOUR-ACTUAL-SERVICE.onrender.com
```

Use the real Render URL from the dashboard. The script verifies backend readiness, builds the React frontend with that public API URL in an isolated output folder, creates/updates a public Static Space, uploads the built files, and updates the local README. Commit/push the README after successful publication.

It is essential to set the Render CORS origin to the Space's actual application host (`https://anf001-helio-solar-intelligence.static.hf.space` for this Static Space). For an existing Render service, update the environment variable in its dashboard and redeploy; editing `render.yaml` alone may not update an independently created service. If you change the Space name, update HELIO_CORS_ORIGINS. The OpenAPI and Swagger links in the dashboard point to the real API host.

## 4. Submit

- GitHub source repository
- Public Hugging Face Static Space dashboard link
- Public Render /docs endpoint
- docs/architecture/helio-pipeline-free.png and docs/architecture/dvc-dag.md

This split hosting architecture requires no local working Docker engine; Render builds the image remotely. Static Spaces do not execute Python server code. The Python server runs on Render.
