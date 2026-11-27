"""Build a browser-openable and PDF-ready visual documentation guide."""

from __future__ import annotations

import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"
MANIFEST = ASSETS / "code-manifest.json"
OUTPUT = DOCS / "FitMate_AI_Visual_Documentation.html"


def page(title: str, image: str, css_class: str = "image") -> str:
    return f'''<section class="page">
  <h2>{html.escape(title)}</h2>
  <img class="{css_class}" src="{html.escape(image)}" alt="{html.escape(title)}" />
</section>'''


def main() -> None:
    manifest: dict[str, list[str]] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    intro = """
<section class="cover">
  <h1>FitMate AI Visual Documentation</h1>
  <p>This document explains the frontend, backend, API connection, and every maintained source file in the project. Each code page below is a PNG screenshot, so this guide can be opened directly in any web browser or printed as a PDF.</p>
  <dl>
    <dt>Frontend</dt><dd>React and Vite at http://127.0.0.1:5173</dd>
    <dt>Backend</dt><dd>FastAPI at http://127.0.0.1:8000</dd>
    <dt>API documentation</dt><dd>http://127.0.0.1:8000/docs</dd>
    <dt>AI security</dt><dd>The Gemini API key remains on the backend and is never exposed to the browser.</dd>
  </dl>
</section>
"""
    overview = "\n".join(
        [
            page("FitMate AI Frontend", "assets/frontend-login.png", "wide"),
            page("FitMate AI Connection Flow", "assets/connection-flow.png", "wide"),
            page("Backend Health API", "assets/backend-health.png", "wide"),
            page("FastAPI Interactive API Documentation", "assets/backend-api-docs.png", "wide"),
            page("Backend API Route Index", "assets/backend-api-routes.png", "wide"),
        ]
    )
    source_pages = []
    for relative_path, screenshots in manifest.items():
        for number, asset in enumerate(screenshots, start=1):
            source_pages.append(page(f"{relative_path} - Code Screenshot {number}", asset.replace("docs/", ""), "code"))

    document = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>FitMate AI Visual Documentation</title>
<style>
  @page {{ size: A4 landscape; margin: 12mm; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #e2e8f0; color: #0f172a; font-family: Arial, sans-serif; }}
  .cover, .page {{ width: min(1120px, calc(100% - 32px)); margin: 20px auto; padding: 32px; background: white; border-radius: 12px; box-shadow: 0 8px 24px rgba(15, 23, 42, .12); }}
  .cover {{ min-height: 560px; display: flex; flex-direction: column; justify-content: center; }}
  h1 {{ margin: 0 0 18px; font-size: 38px; color: #000; }}
  h2 {{ margin: 0 0 18px; font-size: 19px; color: #000; word-break: break-word; }}
  p {{ max-width: 850px; font-size: 18px; line-height: 1.6; }}
  dl {{ max-width: 900px; border-top: 1px solid #cbd5e1; }}
  dt {{ margin-top: 14px; font-weight: 700; }}
  dd {{ margin: 4px 0 0; line-height: 1.45; }}
  img {{ display: block; width: 100%; height: auto; border: 1px solid #cbd5e1; }}
  .code {{ image-rendering: auto; }}
  @media print {{
    body {{ background: white; }}
    .cover, .page {{ width: auto; margin: 0; padding: 0; border-radius: 0; box-shadow: none; break-after: page; page-break-after: always; }}
    .cover {{ min-height: auto; padding-top: 30mm; }}
    h2 {{ font-size: 15pt; margin-bottom: 7mm; }}
    p {{ font-size: 12pt; }}
    img {{ max-height: 175mm; object-fit: contain; object-position: left top; }}
  }}
</style>
</head>
<body>
{intro}
{overview}
{chr(10).join(source_pages)}
</body>
</html>'''
    OUTPUT.write_text(document, encoding="utf-8")
    print(f"Created {OUTPUT.name} with {len(source_pages)} code-image pages.")


if __name__ == "__main__":
    main()
