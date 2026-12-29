"""Generate editable SVGs and 2x PNGs. Install playwright and run playwright install chromium."""
from pathlib import Path
from xml.sax.saxutils import escape

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/architecture"
WIDTH, HEIGHT = 1600, 690
STAGES = [
    ("Entraînement", "Training", "DVC · scikit-learn · MLflow",
     "Sélection du modèle par MAE", "Model selection by validation MAE"),
    ("Modèle et API", "Model and API", "model.joblib · FastAPI",
     "POST /api/v1/forecast", "POST /api/v1/forecast"),
    ("Intégration continue", "Continuous integration", "GitHub Actions",
     "Reproduction DVC et tests de l’API", "DVC reproduction and API tests"),
    ("Construction", "Build", "Vite · Docker",
     "Compilation React et test du conteneur", "React build and container checks"),
    ("Déploiement", "Deployment", "Hugging Face Spaces ↔ Render",
     "Interface sur Spaces, API sur Render", "Dashboard on Spaces, API on Render"),
    ("Suivi", "Monitoring", "PSI · Evidently · FastAPI",
     "Dérive hors ligne et état de l’API", "Offline drift and API health"),
]
INK = "#16181b"
MUTED = "#525962"


def diagram(en):
    logo = (ROOT / "frontend/public/helio-aluminium.svg").read_text(encoding="utf-8")
    logo = logo.replace('width="756" height="184"', 'x="72" y="34" width="156" height="38"')
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}">',
        '<rect width="100%" height="100%" fill="#fcfcfa"/>',
        f'<rect width="100%" height="106" fill="{INK}"/>', logo,
        '<g font-family="Arial, sans-serif">',
    ]

    def label(x, y, content, size=23, color=INK, weight=400, align="start"):
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" '
                     f'text-anchor="{align}">{escape(content)}</text>')

    label(1528, 63, "MLOps architecture" if en else "Architecture MLOps", 29, "#ededeb", 400, "end")
    # The continuous flow returns to training only after human review.
    parts.append(
        '<g fill="none" stroke="#858c92" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M136 184H565m-11 -8 11 8 -11 8 M642 184H1071m-11 -8 11 8 -11 8 '
        'M1148 184H1496Q1528 184 1528 216V438Q1528 470 1496 470H1148m11 -8 -11 8 11 8 '
        'M1071 470H642m11 -8 -11 8 11 8 M565 470H136m11 -8 -11 8 11 8"/>'
        '<path d="M96 431V370" stroke-dasharray="5 6"/><path d="M88 380L96 369L104 380"/></g>')
    label(120, 408, "Human review" if en else "Révision humaine", 21, MUTED)
    for n, (fr, eng, stack, note_fr, note_en) in enumerate(STAGES):
        x = [96, 602, 1108, 1108, 602, 96][n]
        y = 184 if n < 3 else 470
        parts.append(f'<circle cx="{x}" cy="{y}" r="26" fill="#ffce50"/>')
        label(x, y+8, f"0{n+1}", 22, INK, 700, "middle")
        label(x-24, y+76, eng if en else fr, 34, INK, 700)
        label(x-24, y+120, stack, 25)
        label(x-24, y+156, note_en if en else note_fr, 23, MUTED)
    parts.append("</g></svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    with sync_playwright() as pw:
        channel = None if Path(pw.chromium.executable_path).exists() else "chrome"
        browser = pw.chromium.launch(channel=channel)
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=2)
        for en in (False, True):
            path = OUT / ("helio-pipeline-en.svg" if en else "helio-pipeline-free.svg")
            path.write_text(diagram(en), encoding="utf-8")
            page.goto(path.as_uri())
            page.screenshot(path=path.with_suffix(".png"))
        browser.close()
