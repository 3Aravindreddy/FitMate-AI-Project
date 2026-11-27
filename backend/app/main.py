"""FastAPI application entry point for FitMate AI."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select

from .config import get_settings
from .database import SessionLocal, init_db
from .models import UserProfile
from .routers import auth, chat, completions, profiles, recommendations
from .schemas import SAFETY_DISCLAIMER

logger = logging.getLogger(__name__)


def seed_demo_profile() -> None:
    """Create a synthetic demo student profile if the database is empty."""
    with SessionLocal() as db:
        existing = db.scalar(select(UserProfile).limit(1))
        if not existing:
            db.add(
                UserProfile(
                    display_name="Aarav (Demo Student)",
                    fitness_goal="general_fitness",
                    experience_level="beginner",
                    dietary_preference="vegetarian",
                )
            )
            db.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize the configured database schema and demo seed data on startup."""
    try:
        init_db()
        seed_demo_profile()
    except Exception:  # noqa: BLE001
        # Keep startup diagnostics useful without emitting a connection URL or secrets.
        logger.error("Database initialization failed. Check database availability and configuration.")
        raise RuntimeError("Database initialization failed.") from None
    yield


settings = get_settings()

app = FastAPI(
    title="FitMate AI API",
    version=settings.app_version,
    description="AI-Powered Adaptive Fitness & Wellness Companion for Students and Employees",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def safe_global_exception_handler(_request: Request, _exc: Exception) -> JSONResponse:
    """Prevent leaking internal stack traces or credentials in API responses."""
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected server error occurred. Please try again."},
    )


@app.get("/api/health", tags=["health"])
def health_check() -> dict:
    """Report service status and non-sensitive AI configuration mode."""
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "ai_mode": "hybrid_ai" if settings.has_external_ai else "rules_fallback",
        "ai_provider": settings.fitmate_ai_provider if settings.has_external_ai else "local_rules",
        "ai_model": settings.fitmate_ai_model if settings.has_external_ai else None,
        "safety_disclaimer": SAFETY_DISCLAIMER,
    }


app.include_router(profiles.router)
app.include_router(auth.router)
app.include_router(recommendations.router)
app.include_router(completions.router)
app.include_router(chat.router)
