# FitMate AI — Visual Code Guide

FitMate AI is an adaptive fitness companion for students and employees. This README is deliberately visual: it includes a live frontend capture, verified backend/API snapshots, connection flow, and syntax-highlighted screenshots of every authored backend and frontend source file.

## Live Application Screenshots

### Frontend — React + Vite

![FitMate AI frontend login screen](docs/assets/frontend-login.png)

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

Health endpoint captured while generating this README (`HTTP 200`):

```json
{
  "status": "ok",
  "app": "FitMate AI",
  "version": "1.0.0",
  "ai_mode": "hybrid_ai",
  "ai_provider": "gemini",
  "ai_model": "gemini-3.5-flash-lite",
  "safety_disclaimer": "General wellness guidance only \u2014 not medical advice. Stop immediately if you feel sharp pain, dizziness, or unusual discomfort, and consult a qualified professional."
}
```

Detected API route groups:

```text
• /api/auth/login
• /api/auth/signup
• /api/chat
• /api/chat/{user_id}
• /api/completions
• /api/completions/{user_id}
• /api/health
• /api/profiles
• /api/profiles/{user_id}
• /api/recommendations
• /api/recommendations/latest/{user_id}
• /api/recommendations/{recommendation_id}/modify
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

<details>
<summary><code>.env.example</code> — 1 code screenshot(s)</summary>

![.env.example — screen 1](docs/assets/code/_env_example--1.png)

</details>
<details>
<summary><code>.gitignore</code> — 1 code screenshot(s)</summary>

![.gitignore — screen 1](docs/assets/code/_gitignore--1.png)

</details>
<details>
<summary><code>backend/requirements.txt</code> — 1 code screenshot(s)</summary>

![backend/requirements.txt — screen 1](docs/assets/code/backend__requirements_txt--1.png)

</details>
<details>
<summary><code>backend/app/__init__.py</code> — 1 code screenshot(s)</summary>

![backend/app/__init__.py — screen 1](docs/assets/code/backend__app____init___py--1.png)

</details>
<details>
<summary><code>backend/app/config.py</code> — 1 code screenshot(s)</summary>

![backend/app/config.py — screen 1](docs/assets/code/backend__app__config_py--1.png)

</details>
<details>
<summary><code>backend/app/database.py</code> — 2 code screenshot(s)</summary>

![backend/app/database.py — screen 1](docs/assets/code/backend__app__database_py--1.png)

![backend/app/database.py — screen 2](docs/assets/code/backend__app__database_py--2.png)

</details>
<details>
<summary><code>backend/app/main.py</code> — 2 code screenshot(s)</summary>

![backend/app/main.py — screen 1](docs/assets/code/backend__app__main_py--1.png)

![backend/app/main.py — screen 2](docs/assets/code/backend__app__main_py--2.png)

</details>
<details>
<summary><code>backend/app/models.py</code> — 3 code screenshot(s)</summary>

![backend/app/models.py — screen 1](docs/assets/code/backend__app__models_py--1.png)

![backend/app/models.py — screen 2](docs/assets/code/backend__app__models_py--2.png)

![backend/app/models.py — screen 3](docs/assets/code/backend__app__models_py--3.png)

</details>
<details>
<summary><code>backend/app/schemas.py</code> — 5 code screenshot(s)</summary>

![backend/app/schemas.py — screen 1](docs/assets/code/backend__app__schemas_py--1.png)

![backend/app/schemas.py — screen 2](docs/assets/code/backend__app__schemas_py--2.png)

![backend/app/schemas.py — screen 3](docs/assets/code/backend__app__schemas_py--3.png)

![backend/app/schemas.py — screen 4](docs/assets/code/backend__app__schemas_py--4.png)

![backend/app/schemas.py — screen 5](docs/assets/code/backend__app__schemas_py--5.png)

</details>
<details>
<summary><code>backend/app/data/exercises.json</code> — 11 code screenshot(s)</summary>

![backend/app/data/exercises.json — screen 1](docs/assets/code/backend__app__data__exercises_json--1.png)

![backend/app/data/exercises.json — screen 2](docs/assets/code/backend__app__data__exercises_json--2.png)

![backend/app/data/exercises.json — screen 3](docs/assets/code/backend__app__data__exercises_json--3.png)

![backend/app/data/exercises.json — screen 4](docs/assets/code/backend__app__data__exercises_json--4.png)

![backend/app/data/exercises.json — screen 5](docs/assets/code/backend__app__data__exercises_json--5.png)

![backend/app/data/exercises.json — screen 6](docs/assets/code/backend__app__data__exercises_json--6.png)

![backend/app/data/exercises.json — screen 7](docs/assets/code/backend__app__data__exercises_json--7.png)

![backend/app/data/exercises.json — screen 8](docs/assets/code/backend__app__data__exercises_json--8.png)

![backend/app/data/exercises.json — screen 9](docs/assets/code/backend__app__data__exercises_json--9.png)

![backend/app/data/exercises.json — screen 10](docs/assets/code/backend__app__data__exercises_json--10.png)

![backend/app/data/exercises.json — screen 11](docs/assets/code/backend__app__data__exercises_json--11.png)

</details>
<details>
<summary><code>backend/app/routers/auth.py</code> — 2 code screenshot(s)</summary>

![backend/app/routers/auth.py — screen 1](docs/assets/code/backend__app__routers__auth_py--1.png)

![backend/app/routers/auth.py — screen 2](docs/assets/code/backend__app__routers__auth_py--2.png)

</details>
<details>
<summary><code>backend/app/routers/__init__.py</code> — 1 code screenshot(s)</summary>

![backend/app/routers/__init__.py — screen 1](docs/assets/code/backend__app__routers____init___py--1.png)

</details>
<details>
<summary><code>backend/app/routers/chat.py</code> — 2 code screenshot(s)</summary>

![backend/app/routers/chat.py — screen 1](docs/assets/code/backend__app__routers__chat_py--1.png)

![backend/app/routers/chat.py — screen 2](docs/assets/code/backend__app__routers__chat_py--2.png)

</details>
<details>
<summary><code>backend/app/routers/completions.py</code> — 2 code screenshot(s)</summary>

![backend/app/routers/completions.py — screen 1](docs/assets/code/backend__app__routers__completions_py--1.png)

![backend/app/routers/completions.py — screen 2](docs/assets/code/backend__app__routers__completions_py--2.png)

</details>
<details>
<summary><code>backend/app/routers/profiles.py</code> — 2 code screenshot(s)</summary>

![backend/app/routers/profiles.py — screen 1](docs/assets/code/backend__app__routers__profiles_py--1.png)

![backend/app/routers/profiles.py — screen 2](docs/assets/code/backend__app__routers__profiles_py--2.png)

</details>
<details>
<summary><code>backend/app/routers/recommendations.py</code> — 4 code screenshot(s)</summary>

![backend/app/routers/recommendations.py — screen 1](docs/assets/code/backend__app__routers__recommendations_py--1.png)

![backend/app/routers/recommendations.py — screen 2](docs/assets/code/backend__app__routers__recommendations_py--2.png)

![backend/app/routers/recommendations.py — screen 3](docs/assets/code/backend__app__routers__recommendations_py--3.png)

![backend/app/routers/recommendations.py — screen 4](docs/assets/code/backend__app__routers__recommendations_py--4.png)

</details>
<details>
<summary><code>backend/app/services/ai_adapter.py</code> — 4 code screenshot(s)</summary>

![backend/app/services/ai_adapter.py — screen 1](docs/assets/code/backend__app__services__ai_adapter_py--1.png)

![backend/app/services/ai_adapter.py — screen 2](docs/assets/code/backend__app__services__ai_adapter_py--2.png)

![backend/app/services/ai_adapter.py — screen 3](docs/assets/code/backend__app__services__ai_adapter_py--3.png)

![backend/app/services/ai_adapter.py — screen 4](docs/assets/code/backend__app__services__ai_adapter_py--4.png)

</details>
<details>
<summary><code>backend/app/services/__init__.py</code> — 1 code screenshot(s)</summary>

![backend/app/services/__init__.py — screen 1](docs/assets/code/backend__app__services____init___py--1.png)

</details>
<details>
<summary><code>backend/app/services/chatbot_service.py</code> — 4 code screenshot(s)</summary>

![backend/app/services/chatbot_service.py — screen 1](docs/assets/code/backend__app__services__chatbot_service_py--1.png)

![backend/app/services/chatbot_service.py — screen 2](docs/assets/code/backend__app__services__chatbot_service_py--2.png)

![backend/app/services/chatbot_service.py — screen 3](docs/assets/code/backend__app__services__chatbot_service_py--3.png)

![backend/app/services/chatbot_service.py — screen 4](docs/assets/code/backend__app__services__chatbot_service_py--4.png)

</details>
<details>
<summary><code>backend/app/services/context_validator.py</code> — 1 code screenshot(s)</summary>

![backend/app/services/context_validator.py — screen 1](docs/assets/code/backend__app__services__context_validator_py--1.png)

</details>
<details>
<summary><code>backend/app/services/output_validator.py</code> — 2 code screenshot(s)</summary>

![backend/app/services/output_validator.py — screen 1](docs/assets/code/backend__app__services__output_validator_py--1.png)

![backend/app/services/output_validator.py — screen 2](docs/assets/code/backend__app__services__output_validator_py--2.png)

</details>
<details>
<summary><code>backend/app/services/recommendation_engine.py</code> — 3 code screenshot(s)</summary>

![backend/app/services/recommendation_engine.py — screen 1](docs/assets/code/backend__app__services__recommendation_engine_py--1.png)

![backend/app/services/recommendation_engine.py — screen 2](docs/assets/code/backend__app__services__recommendation_engine_py--2.png)

![backend/app/services/recommendation_engine.py — screen 3](docs/assets/code/backend__app__services__recommendation_engine_py--3.png)

</details>
<details>
<summary><code>backend/tests/test_fitmate_api.py</code> — 7 code screenshot(s)</summary>

![backend/tests/test_fitmate_api.py — screen 1](docs/assets/code/backend__tests__test_fitmate_api_py--1.png)

![backend/tests/test_fitmate_api.py — screen 2](docs/assets/code/backend__tests__test_fitmate_api_py--2.png)

![backend/tests/test_fitmate_api.py — screen 3](docs/assets/code/backend__tests__test_fitmate_api_py--3.png)

![backend/tests/test_fitmate_api.py — screen 4](docs/assets/code/backend__tests__test_fitmate_api_py--4.png)

![backend/tests/test_fitmate_api.py — screen 5](docs/assets/code/backend__tests__test_fitmate_api_py--5.png)

![backend/tests/test_fitmate_api.py — screen 6](docs/assets/code/backend__tests__test_fitmate_api_py--6.png)

![backend/tests/test_fitmate_api.py — screen 7](docs/assets/code/backend__tests__test_fitmate_api_py--7.png)

</details>
<details>
<summary><code>frontend/index.html</code> — 1 code screenshot(s)</summary>

![frontend/index.html — screen 1](docs/assets/code/frontend__index_html--1.png)

</details>
<details>
<summary><code>frontend/package.json</code> — 1 code screenshot(s)</summary>

![frontend/package.json — screen 1](docs/assets/code/frontend__package_json--1.png)

</details>
<details>
<summary><code>frontend/vite.config.js</code> — 1 code screenshot(s)</summary>

![frontend/vite.config.js — screen 1](docs/assets/code/frontend__vite_config_js--1.png)

</details>
<details>
<summary><code>frontend/src/main.jsx</code> — 1 code screenshot(s)</summary>

![frontend/src/main.jsx — screen 1](docs/assets/code/frontend__src__main_jsx--1.png)

</details>
<details>
<summary><code>frontend/src/App.jsx</code> — 4 code screenshot(s)</summary>

![frontend/src/App.jsx — screen 1](docs/assets/code/frontend__src__App_jsx--1.png)

![frontend/src/App.jsx — screen 2](docs/assets/code/frontend__src__App_jsx--2.png)

![frontend/src/App.jsx — screen 3](docs/assets/code/frontend__src__App_jsx--3.png)

![frontend/src/App.jsx — screen 4](docs/assets/code/frontend__src__App_jsx--4.png)

</details>
<details>
<summary><code>frontend/src/index.css</code> — 2 code screenshot(s)</summary>

![frontend/src/index.css — screen 1](docs/assets/code/frontend__src__index_css--1.png)

![frontend/src/index.css — screen 2](docs/assets/code/frontend__src__index_css--2.png)

</details>
<details>
<summary><code>frontend/src/api/client.js</code> — 1 code screenshot(s)</summary>

![frontend/src/api/client.js — screen 1](docs/assets/code/frontend__src__api__client_js--1.png)

</details>
<details>
<summary><code>frontend/src/context/AppContext.jsx</code> — 1 code screenshot(s)</summary>

![frontend/src/context/AppContext.jsx — screen 1](docs/assets/code/frontend__src__context__AppContext_jsx--1.png)

</details>
<details>
<summary><code>frontend/src/pages/AuthPage.jsx</code> — 5 code screenshot(s)</summary>

![frontend/src/pages/AuthPage.jsx — screen 1](docs/assets/code/frontend__src__pages__AuthPage_jsx--1.png)

![frontend/src/pages/AuthPage.jsx — screen 2](docs/assets/code/frontend__src__pages__AuthPage_jsx--2.png)

![frontend/src/pages/AuthPage.jsx — screen 3](docs/assets/code/frontend__src__pages__AuthPage_jsx--3.png)

![frontend/src/pages/AuthPage.jsx — screen 4](docs/assets/code/frontend__src__pages__AuthPage_jsx--4.png)

![frontend/src/pages/AuthPage.jsx — screen 5](docs/assets/code/frontend__src__pages__AuthPage_jsx--5.png)

</details>
<details>
<summary><code>frontend/src/components/ChatBotView.jsx</code> — 4 code screenshot(s)</summary>

![frontend/src/components/ChatBotView.jsx — screen 1](docs/assets/code/frontend__src__components__ChatBotView_jsx--1.png)

![frontend/src/components/ChatBotView.jsx — screen 2](docs/assets/code/frontend__src__components__ChatBotView_jsx--2.png)

![frontend/src/components/ChatBotView.jsx — screen 3](docs/assets/code/frontend__src__components__ChatBotView_jsx--3.png)

![frontend/src/components/ChatBotView.jsx — screen 4](docs/assets/code/frontend__src__components__ChatBotView_jsx--4.png)

</details>
<details>
<summary><code>frontend/src/components/ContextForm.jsx</code> — 5 code screenshot(s)</summary>

![frontend/src/components/ContextForm.jsx — screen 1](docs/assets/code/frontend__src__components__ContextForm_jsx--1.png)

![frontend/src/components/ContextForm.jsx — screen 2](docs/assets/code/frontend__src__components__ContextForm_jsx--2.png)

![frontend/src/components/ContextForm.jsx — screen 3](docs/assets/code/frontend__src__components__ContextForm_jsx--3.png)

![frontend/src/components/ContextForm.jsx — screen 4](docs/assets/code/frontend__src__components__ContextForm_jsx--4.png)

![frontend/src/components/ContextForm.jsx — screen 5](docs/assets/code/frontend__src__components__ContextForm_jsx--5.png)

</details>
<details>
<summary><code>frontend/src/components/Dashboard.jsx</code> — 4 code screenshot(s)</summary>

![frontend/src/components/Dashboard.jsx — screen 1](docs/assets/code/frontend__src__components__Dashboard_jsx--1.png)

![frontend/src/components/Dashboard.jsx — screen 2](docs/assets/code/frontend__src__components__Dashboard_jsx--2.png)

![frontend/src/components/Dashboard.jsx — screen 3](docs/assets/code/frontend__src__components__Dashboard_jsx--3.png)

![frontend/src/components/Dashboard.jsx — screen 4](docs/assets/code/frontend__src__components__Dashboard_jsx--4.png)

</details>
<details>
<summary><code>frontend/src/components/GymHero3D.jsx</code> — 2 code screenshot(s)</summary>

![frontend/src/components/GymHero3D.jsx — screen 1](docs/assets/code/frontend__src__components__GymHero3D_jsx--1.png)

![frontend/src/components/GymHero3D.jsx — screen 2](docs/assets/code/frontend__src__components__GymHero3D_jsx--2.png)

</details>
<details>
<summary><code>frontend/src/components/HistoryView.jsx</code> — 2 code screenshot(s)</summary>

![frontend/src/components/HistoryView.jsx — screen 1](docs/assets/code/frontend__src__components__HistoryView_jsx--1.png)

![frontend/src/components/HistoryView.jsx — screen 2](docs/assets/code/frontend__src__components__HistoryView_jsx--2.png)

</details>
<details>
<summary><code>frontend/src/components/Navbar.jsx</code> — 2 code screenshot(s)</summary>

![frontend/src/components/Navbar.jsx — screen 1](docs/assets/code/frontend__src__components__Navbar_jsx--1.png)

![frontend/src/components/Navbar.jsx — screen 2](docs/assets/code/frontend__src__components__Navbar_jsx--2.png)

</details>
<details>
<summary><code>frontend/src/components/ProfileView.jsx</code> — 5 code screenshot(s)</summary>

![frontend/src/components/ProfileView.jsx — screen 1](docs/assets/code/frontend__src__components__ProfileView_jsx--1.png)

![frontend/src/components/ProfileView.jsx — screen 2](docs/assets/code/frontend__src__components__ProfileView_jsx--2.png)

![frontend/src/components/ProfileView.jsx — screen 3](docs/assets/code/frontend__src__components__ProfileView_jsx--3.png)

![frontend/src/components/ProfileView.jsx — screen 4](docs/assets/code/frontend__src__components__ProfileView_jsx--4.png)

![frontend/src/components/ProfileView.jsx — screen 5](docs/assets/code/frontend__src__components__ProfileView_jsx--5.png)

</details>
<details>
<summary><code>frontend/src/components/RecommendationView.jsx</code> — 7 code screenshot(s)</summary>

![frontend/src/components/RecommendationView.jsx — screen 1](docs/assets/code/frontend__src__components__RecommendationView_jsx--1.png)

![frontend/src/components/RecommendationView.jsx — screen 2](docs/assets/code/frontend__src__components__RecommendationView_jsx--2.png)

![frontend/src/components/RecommendationView.jsx — screen 3](docs/assets/code/frontend__src__components__RecommendationView_jsx--3.png)

![frontend/src/components/RecommendationView.jsx — screen 4](docs/assets/code/frontend__src__components__RecommendationView_jsx--4.png)

![frontend/src/components/RecommendationView.jsx — screen 5](docs/assets/code/frontend__src__components__RecommendationView_jsx--5.png)

![frontend/src/components/RecommendationView.jsx — screen 6](docs/assets/code/frontend__src__components__RecommendationView_jsx--6.png)

![frontend/src/components/RecommendationView.jsx — screen 7](docs/assets/code/frontend__src__components__RecommendationView_jsx--7.png)

</details>
<details>
<summary><code>frontend/src/components/SafetyBanner.jsx</code> — 1 code screenshot(s)</summary>

![frontend/src/components/SafetyBanner.jsx — screen 1](docs/assets/code/frontend__src__components__SafetyBanner_jsx--1.png)

</details>
<details>
<summary><code>frontend/src/components/Sidebar.jsx</code> — 2 code screenshot(s)</summary>

![frontend/src/components/Sidebar.jsx — screen 1](docs/assets/code/frontend__src__components__Sidebar_jsx--1.png)

![frontend/src/components/Sidebar.jsx — screen 2](docs/assets/code/frontend__src__components__Sidebar_jsx--2.png)

</details>
<details>
<summary><code>frontend/src/components/ThemeToggle.jsx</code> — 1 code screenshot(s)</summary>

![frontend/src/components/ThemeToggle.jsx — screen 1](docs/assets/code/frontend__src__components__ThemeToggle_jsx--1.png)

</details>
<details>
<summary><code>tools/generate_readme_assets.py</code> — 7 code screenshot(s)</summary>

![tools/generate_readme_assets.py — screen 1](docs/assets/code/tools__generate_readme_assets_py--1.png)

![tools/generate_readme_assets.py — screen 2](docs/assets/code/tools__generate_readme_assets_py--2.png)

![tools/generate_readme_assets.py — screen 3](docs/assets/code/tools__generate_readme_assets_py--3.png)

![tools/generate_readme_assets.py — screen 4](docs/assets/code/tools__generate_readme_assets_py--4.png)

![tools/generate_readme_assets.py — screen 5](docs/assets/code/tools__generate_readme_assets_py--5.png)

![tools/generate_readme_assets.py — screen 6](docs/assets/code/tools__generate_readme_assets_py--6.png)

![tools/generate_readme_assets.py — screen 7](docs/assets/code/tools__generate_readme_assets_py--7.png)

</details>

## Regenerate this README after code changes

```powershell
backend\.venv\Scripts\python tools\generate_readme_assets.py
```

The generator recreates all code screenshots and updates this README from the current files. To refresh the live frontend image, run the Chrome screenshot command described in the project handoff or capture the page again at `http://127.0.0.1:5173`.
