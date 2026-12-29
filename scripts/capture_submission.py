"""Generate editable SVGs and 2x PNGs. Install playwright and run playwright install chromium."""
from pathlib import Path
from xml.sax.saxutils import escape

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/architecture"
STAGES = [
    ("Entraînement", "Training", "DVC  /  scikit-learn  /  MLflow",
     "ERA5 · 5 villes · 2024–2025|Ridge ou boosting selon la MAE",
     "ERA5 · 5 cities · 2024–2025|Ridge or boosting by validation MAE"),
    ("Modèle et API", "Model and API", "model.joblib  /  FastAPI",
     "Prévision horaire et bilan de charge|POST /api/v1/forecast",
     "Hourly estimates and battery balance|POST /api/v1/forecast"),
    ("Intégration continue", "Continuous integration", "GitHub Actions",
     "Push sur main ou pull request|dvc repro --force et tests pytest",
     "Push to main or pull request|dvc repro --force and pytest"),
    ("Construction", "Build", "Vite  /  Docker",
     "Compilation de l’interface React|Tests du conteneur sur le port 7860",
     "Compile the React dashboard|Test the container on port 7860"),
    ("Déploiement", "Deployment", "Hugging Face Spaces  ↔  Render",
     "Spaces reçoit React après la CI|Render déploie l’API depuis Git",
     "CI publishes React to Spaces|Render deploys the API from Git"),
    ("Suivi", "Monitoring", "PSI  /  Evidently  /  FastAPI",
     "Dérive hors ligne · Evidently en option|MAE, RMSE, R² et état de l’API",
     "Offline drift · optional Evidently report|MAE, RMSE, R² and API health"),
]
INK = "#151719"
MUTED = "#50575b"
GOLD = "#ffca45"


def diagram(en):
    logo = (ROOT / "frontend/public/helio-aluminium.svg").read_text(encoding="utf-8")
    logo = logo.replace('width="756" height="184"', 'x="76" y="58" width="244" height="60"')
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="940" viewBox="0 0 1600 940">',
             '<rect width="1600" height="940" fill="#fafaf7"/>',
             f'<rect width="1600" height="176" fill="{INK}"/>', logo,
             '<path d="M368 55V121" stroke="#55585a"/>',
             '<g font-family="Arial, sans-serif">']
    add = parts.append

    def label(x, y, content, size=23, color=INK, weight=400, align="start"):
        add(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{align}">{escape(content)}</text>')

    label(418, 103, "MLOps architecture" if en else "Architecture MLOps", 44, "white", 600)
    label(1524, 81, "MADAGASCAR", 20, GOLD, 700, "end")
    label(1524, 113, "24-hour simulation" if en else "Simulation sur 24 h", 22, "#dadcde", 400, "end")
    # Continuous path from training to monitoring. Only the review step is manual.
    add('<g fill="none" stroke="#777e80" stroke-width="2.5">'
        '<path d="M144 266H561m-12 -9 12 9 -12 9 M651 266H1068m-12 -9 12 9 -12 9 '
        'M1158 266H1490Q1520 266 1520 296V571Q1520 601 1490 601H1158m12 -9 -12 9 12 9 '
        'M1068 601H651m12 -9 -12 9 12 9 M561 601H144m12 -9 -12 9 12 9"/>'
        '<path d="M100 559V497" stroke-dasharray="6 5"/><path d="M91 508L100 496L109 508"/></g>')
    label(122, 536, "Human review" if en else "Révision humaine", 21, MUTED, 600)
    for n, (fr, eng, stack, notes_fr, notes_en) in enumerate(STAGES):
        x = [100, 607, 1114, 1114, 607, 100][n]
        y = 266 if n < 3 else 601
        add(f'<circle cx="{x}" cy="{y}" r="32" fill="{GOLD}"/>')
        label(x, y+9, f"0{n+1}", 25, INK, 700, "middle")
        label(x-24, y+91, eng if en else fr, 35, INK, 700)
        label(x-24, y+136, stack, 24, INK, 600)
        for line, note in enumerate((notes_en if en else notes_fr).split("|")):
            label(x-24, y+175+line*33, note, 23, MUTED)
    add('<path d="M76 855H1524" stroke="#c6c9c8" stroke-width="2"/>')
    label(76, 905, "Open-Meteo  /  ERA5", 22, INK, 600)
    label(1524, 905, "Simulated solar production and power demand" if en else
          "Production solaire et consommation simulées", 22, MUTED, 400, "end")
    add("</g></svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    with sync_playwright() as pw:
        channel = None if Path(pw.chromium.executable_path).exists() else "chrome"
        browser = pw.chromium.launch(channel=channel)
        page = browser.new_page(viewport={"width": 1600, "height": 940}, device_scale_factor=2)
        for en in (False, True):
            path = OUT / ("helio-pipeline-en.svg" if en else "helio-pipeline-free.svg")
            path.write_text(diagram(en), encoding="utf-8")
            page.goto(path.as_uri())
            page.screenshot(path=path.with_suffix(".png"))
        browser.close()
