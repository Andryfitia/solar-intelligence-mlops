"""Render the six stages of the public HELIO deployment."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

out = Path(__file__).resolve().parents[1] / "docs/architecture"
fig, ax = plt.subplots(figsize=(16, 9))
fig.subplots_adjust(0, 0, 1, 1)
fig.patch.set_facecolor("#f3f6ef")
ax.set(xlim=(0, 16), ylim=(0, 9))
ax.axis("off")
ink, green = "#123b31", "#147052"


def label(x, y, text, size, color=ink, bold=False, **kw):
    ax.text(x, y, text, fontsize=size, color=color, va="center",
            weight="bold" if bold else "normal", **kw)


def card(x, y, number, title, rows):
    dark = number == "05"
    ax.add_patch(FancyBboxPatch((x, y), 4.48, 2.46, boxstyle="round,pad=.01,rounding_size=.16",
                               facecolor=ink if dark else "white", edgecolor="#d7e2d7"))
    label(x+.24, y+2.02, number, 13, "#ffe278" if dark else green, True)
    label(x+.72, y+2.02, title, 15, "white" if dark else ink, True)
    for i, line in enumerate(rows):
        label(x+.24, y+1.48-i*.38, line, 11.7, "white" if dark else ink, i == 0)


def arrow(x, y, u, v, dashed=False):
    ax.add_patch(FancyArrowPatch((x, y), (u, v), arrowstyle="-|>", mutation_scale=16,
                                color=green, lw=1.8, linestyle="--" if dashed else "-"))


label(.65, 8.35, "HELIO.", 31, ink, True)
label(2.8, 8.35, "Prévision solaire et autonomie énergétique", 22)
label(15.35, 8.35, "MADAGASCAR   /   MLOPS", 11, green, True, ha="right")
label(.66, 7.79, "Données historiques de cinq villes  ·  Production et consommation simulées  ·  Horizon de 24 heures", 13)
card(.65, 4.88, "01", "Entraînement", [
    "DVC  /  scikit-learn  /  MLflow", "ERA5 → validation → variables",
    "Ridge et gradient boosting", "Sélection chronologique et suivi des essais"])
card(5.76, 4.88, "02", "Modèle et API", [
    "model.joblib  →  FastAPI", "Modèle validé et versionné avec Git",
    "POST /api/v1/forecast", "Prévision horaire et bilan de la batterie"])
card(10.87, 4.88, "03", "Intégration continue", [
    "GitHub Actions", "Push ou pull request → dvc repro",
    "Tests Pytest du modèle et de l’API", "Rapports de performance et d’écart"])
card(10.87, 1.53, "04", "Construction", [
    "Docker  /  Vite", "Compilation React et image Python",
    "Tests du conteneur sur le port 7860", "Santé, prévision et interface"])
card(5.76, 1.53, "05", "Déploiement", [
    "Hugging Face Spaces  ↔  Render", "React statique → HTTPS → FastAPI",
    "Spaces via Actions sur main avec jeton", "Render reconstruit Docker depuis GitHub"])
card(.65, 1.53, "06", "Suivi et révision", [
    "PSI  /  Evidently  /  API", "Dérive hors ligne sur le jeu de test",
    "MAE, RMSE, R² et contrôle de /health", "Réentraînement après examen humain"])
for x in [5.15, 10.26]:
    arrow(x, 6.1, x+.58, 6.1)
    arrow(x+.58, 2.75, x, 2.75)
arrow(13.1, 4.85, 13.1, 4.01)
arrow(2.88, 4.01, 2.88, 4.85, True)
label(3.09, 4.42, "Révision", 10, green, True)
label(.66, .97, "Traçabilité", 12, green, True)
label(2.08, .97, "dvc.yaml  →  dvc.lock  →  expériences MLflow  →  évaluation sur une période réservée  →  modèle approuvé", 12)
label(.66, .46, "github.com/Andryfitia/solar-intelligence-mlops", 11, ink, True)
label(15.35, .46, "huggingface.co/spaces/ANF001/helio-solar-intelligence", 11, ink, True, ha="right")
for suffix in ("png", "svg"):
    fig.savefig(out / f"helio-pipeline-free.{suffix}", dpi=200)
