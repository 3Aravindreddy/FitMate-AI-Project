"""Generate the visual README and code/API screenshot assets for FitMate AI.

Run from the repository root:
    backend\\.venv\\Scripts\\python tools\\generate_readme_assets.py
"""

from __future__ import annotations

import html
import json
import os
import subprocess
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from pygments import highlight
from pygments.formatters import SvgFormatter
from pygments.lexers import TextLexer, get_lexer_for_filename


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "docs" / "assets"
CODE_DIR = ASSET_DIR / "code"
LINES_PER_IMAGE = 52
CHROME_PATHS = (
    Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
    Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"),
    Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"),
)

# Dependencies, virtual environments, lockfiles, compiled bundles, databases, and
# package-marker files are intentionally excluded: they are not authored project code.
SOURCE_FILES = [
    ".env.example",
    ".gitignore",
    "backend/requirements.txt",
    "backend/app/__init__.py",
    "backend/app/config.py",
    "backend/app/database.py",
    "backend/app/main.py",
    "backend/app/models.py",
    "backend/app/schemas.py",
    "backend/app/data/exercises.json",
    "backend/app/routers/auth.py",
    "backend/app/routers/__init__.py",
    "backend/app/routers/chat.py",
    "backend/app/routers/completions.py",
    "backend/app/routers/profiles.py",
    "backend/app/routers/recommendations.py",
    "backend/app/services/ai_adapter.py",
    "backend/app/services/__init__.py",
    "backend/app/services/chatbot_service.py",
    "backend/app/services/context_validator.py",
    "backend/app/services/output_validator.py",
    "backend/app/services/recommendation_engine.py",
    "backend/tests/test_fitmate_api.py",
    "frontend/index.html",
    "frontend/package.json",
    "frontend/vite.config.js",
    "frontend/src/main.jsx",
    "frontend/src/App.jsx",
    "frontend/src/index.css",
    "frontend/src/api/client.js",
    "frontend/src/context/AppContext.jsx",
    "frontend/src/pages/AuthPage.jsx",
    "frontend/src/components/ChatBotView.jsx",
    "frontend/src/components/ContextForm.jsx",
    "frontend/src/components/Dashboard.jsx",
    "frontend/src/components/GymHero3D.jsx",
    "frontend/src/components/HistoryView.jsx",
    "frontend/src/components/Navbar.jsx",
    "frontend/src/components/ProfileView.jsx",
    "frontend/src/components/RecommendationView.jsx",
    "frontend/src/components/SafetyBanner.jsx",
    "frontend/src/components/Sidebar.jsx",
    "frontend/src/components/ThemeToggle.jsx",
    "tools/generate_readme_assets.py",
]


def clean_name(relative_path: str) -> str:
    return relative_path.replace("/", "__").replace(".", "_")


def get_browser_renderer() -> Path:
    """Return a local Chromium browser used only to rasterise documentation SVGs."""
    browser = next((path for path in CHROME_PATHS if path.exists()), None)
    if not browser:
        raise RuntimeError("Chrome or Edge is required to generate PNG README screenshots.")
    return browser


def render_png(svg_path: Path, png_path: Path, height: int = 1050) -> None:
    """Rasterise an SVG into a true PNG image with the local headless browser."""
    if os.environ.get("FITMATE_DOCS_RESUME") == "1" and png_path.exists() and png_path.stat().st_size:
        return
    subprocess.run(
        [
            str(get_browser_renderer()),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1400," + str(height),
            "--screenshot=" + str(png_path),
            svg_path.as_uri(),
        ],
        check=True,
        timeout=30,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if not png_path.exists() or png_path.stat().st_size == 0:
        raise RuntimeError(f"Could not create PNG screenshot: {png_path}")


def fetch_json(url: str) -> tuple[int, object]:
    try:
        with urlopen(url, timeout=3) as response:  # nosec B310 - local development endpoint
            return response.status, json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        return 0, {"status": "unavailable", "reason": type(exc).__name__}


def write_svg_card(filename: str, title: str, lines: list[str]) -> None:
    width = 1300
    height = 110 + len(lines) * 30
    escaped = [html.escape(line) for line in lines]
    text = "\n".join(
        f'<text x="58" y="{84 + index * 30}" class="body">{line}</text>'
        for index, line in enumerate(escaped)
    )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <style>.title{{font:700 24px Segoe UI,Arial;fill:#f8fafc}}.body{{font:16px Consolas,monospace;fill:#dbeafe}}.muted{{font:14px Segoe UI,Arial;fill:#94a3b8}}</style>
  <rect width="100%" height="100%" fill="#0f172a" rx="18"/>
  <rect x="0" y="0" width="100%" height="52" fill="#1e293b" rx="18"/>
  <circle cx="26" cy="26" r="7" fill="#fb7185"/><circle cx="50" cy="26" r="7" fill="#fbbf24"/><circle cx="74" cy="26" r="7" fill="#4ade80"/>
  <text x="105" y="33" class="title">{html.escape(title)}</text>
  {text}
</svg>'''
    svg_path = ASSET_DIR / filename
    svg_path.write_text(svg, encoding="utf-8")
    render_png(svg_path, svg_path.with_suffix(".png"), height=max(300, min(height + 30, 1400)))


def render_code(relative_path: str) -> list[str]:
    source_path = ROOT / relative_path
    text = source_path.read_text(encoding="utf-8")
    source_lines = text.splitlines() or [""]
    try:
        lexer = get_lexer_for_filename(source_path.name, text)
    except Exception:  # noqa: BLE001 - TextLexer is valid for uncommon config files
        lexer = TextLexer()

    pages: list[str] = []
    for page_index, start in enumerate(range(0, len(source_lines), LINES_PER_IMAGE), start=1):
        page_text = "\n".join(source_lines[start : start + LINES_PER_IMAGE])
        svg_name = f"{clean_name(relative_path)}--{page_index}.svg"
        svg_path = CODE_DIR / svg_name
        rendered_svg = highlight(
                page_text,
                lexer,
                SvgFormatter(
                    style="monokai",
                    noclasses=True,
                    linenos=True,
                    fontfamily="Consolas, monospace",
                    fontsize="13px",
                ),
            )
        screenshot_height = max(180, min(1020, len(page_text.splitlines()) * 18 + 40))
        rendered_svg = rendered_svg.replace(
            '<svg xmlns="http://www.w3.org/2000/svg">',
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="1400" '
                f'height="{screenshot_height}" viewBox="0 0 1400 {screenshot_height}">'
                f'<rect width="1400" height="{screenshot_height}" fill="#0f172a"/>'
            ),
        )
        svg_path.write_text(rendered_svg, encoding="utf-8")
        png_name = svg_path.with_suffix(".png").name
        render_png(svg_path, svg_path.with_suffix(".png"), height=screenshot_height)
        pages.append(f"docs/assets/code/{png_name}")
    return pages


def build_readme(manifest: dict[str, list[str]], health: tuple[int, object], openapi: tuple[int, object]) -> str:
    api_routes = []
    if isinstance(openapi[1], dict):
        api_routes = sorted(openapi[1].get("paths", {}).keys())

    sections = []
    for relative_path in SOURCE_FILES:
        screenshots = "\n".join(
            f"\n![{relative_path} — screen {index}]({image_path})"
            for index, image_path in enumerate(manifest[relative_path], start=1)
        )
        sections.append(
            f"<details>\n<summary><code>{relative_path}</code> — {len(manifest[relative_path])} code screenshot(s)</summary>\n"
            f"{screenshots}\n\n</details>"
        )

    health_body = json.dumps(health[1], indent=2)
    api_summary = "\n".join(f"• {path}" for path in api_routes) or "• API unavailable while generating this README"
    frontend_image = "docs/assets/frontend-login.png"

    return f'''# FitMate AI — Visual Code Guide

FitMate AI is an adaptive fitness companion for students and employees. This README is deliberately visual: it includes a live frontend capture, verified backend/API snapshots, connection flow, and syntax-highlighted screenshots of every authored backend and frontend source file.

## Live Application Screenshots

### Frontend — React + Vite

![FitMate AI frontend login screen]({frontend_image})

### Frontend → Backend → Gemini Connection

![FitMate connection flow](docs/assets/connection-flow.png)

### Backend health API — live verification snapshot

![Backend health response](docs/assets/backend-health.png)

### Backend API documentation — FastAPI / Swagger UI

![FastAPI interactive API documentation](docs/assets/backend-api-docs.png)

### Backend API routes — OpenAPI snapshot

![Backend API routes](docs/assets/backend-api-routes.png)

## What each folder contains

```text
FIT_mate_AI project/
├── backend/
│   ├── app/                 FastAPI server, database models, routers, services, exercise data
│   ├── tests/               API and AI-contract tests (uses an isolated test database)
│   └── requirements.txt     Python dependencies
├── frontend/
│   ├── src/                 React pages, components, API client, shared session state and styles
│   ├── index.html           Vite HTML entry point
│   ├── package.json         Frontend dependencies and scripts
│   └── vite.config.js       Vite development proxy: /api → http://127.0.0.1:8000
├── docs/assets/             README screenshots generated from the current source
└── tools/                   Documentation asset generator
```

## API Connection Details

- Frontend: `http://127.0.0.1:5173`
- Backend: `http://127.0.0.1:8000`
- Interactive backend API docs: `http://127.0.0.1:8000/docs`
- Proxy: Vite forwards browser requests beginning with `/api` to FastAPI on port 8000.
- AI: FastAPI keeps the Gemini key on the server. The React application never receives it.

Health endpoint captured while generating this README (`HTTP {health[0]}`):

```json
{health_body}
```

Detected API route groups:

```text
{api_summary}
```

## Run the project

```powershell
# Terminal 1 — backend
cd backend
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000

# Terminal 2 — frontend
cd frontend
npm.cmd run dev
```

Open `http://127.0.0.1:5173`.

## Visual Source-Code Screenshots

Every authored code/configuration file below has a syntax-highlighted screenshot. Generated dependencies (`node_modules`, `.venv`), compiled output (`dist`), SQLite data, Python cache files, and `package-lock.json` are intentionally excluded because they are not maintained application source.

{chr(10).join(sections)}

## Regenerate this README after code changes

```powershell
backend\.venv\Scripts\python tools\generate_readme_assets.py
```

The generator recreates all code screenshots and updates this README from the current files. To refresh the live frontend image, run the Chrome screenshot command described in the project handoff or capture the page again at `http://127.0.0.1:5173`.
'''


def main() -> None:
    CODE_DIR.mkdir(parents=True, exist_ok=True)
    health = fetch_json("http://127.0.0.1:8000/api/health")
    openapi = fetch_json("http://127.0.0.1:8000/openapi.json")

    write_svg_card(
        "connection-flow.svg",
        "FitMate AI request flow",
        [
            "Browser / React interface  (http://127.0.0.1:5173)",
            "          │  fetch('/api/...')",
            "          ▼",
            "Vite development proxy  →  FastAPI server  (http://127.0.0.1:8000)",
            "          │  profile, daily context and recent workout are validated",
            "          ▼",
            "Gemini model (server-side key only)  →  validated plan or scoped coach response",
            "          │",
            "          ▼",
            "SQLite stores profiles, contexts, recommendations, chat and completions",
        ],
    )
    write_svg_card(
        "backend-health.svg",
        f"GET /api/health — HTTP {health[0]}",
        json.dumps(health[1], indent=2).splitlines(),
    )
    write_svg_card(
        "backend-api-routes.svg",
        f"FastAPI OpenAPI route index — HTTP {openapi[0]}",
        [f"{path}" for path in sorted(openapi[1].get("paths", {}))]
        if isinstance(openapi[1], dict)
        else ["OpenAPI document was unavailable."],
    )

    manifest = {relative_path: render_code(relative_path) for relative_path in SOURCE_FILES}
    (ASSET_DIR / "code-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    readme = build_readme(manifest, health, openapi)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    # A standalone documentation entry point for users who want to download or
    # share the visual guide from the docs folder. Image paths are adjusted
    # because this file sits one directory deeper than the root README.
    (ROOT / "docs" / "FitMate_AI_Visual_Documentation.md").write_text(
        readme.replace("docs/assets/", "assets/"), encoding="utf-8"
    )
    print(f"Generated {sum(len(pages) for pages in manifest.values())} code screenshots.")


if __name__ == "__main__":
    main()
