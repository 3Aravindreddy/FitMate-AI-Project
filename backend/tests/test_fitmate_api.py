"""Automated backend unit & API integration tests matching Document 04 test scenarios."""

import json
import os
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Keep test setup away from the developer's actual fitmate.db. This must be
# set before importing application modules, which construct the SQLAlchemy engine.
TEST_DB_PATH = Path(__file__).with_name("fitmate_test.db")
os.environ["FITMATE_DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH.as_posix()}"

from app.config import Settings  # noqa: E402
from app.database import Base, engine  # noqa: E402
from app.main import app, seed_demo_profile  # noqa: E402
from app.services.ai_adapter import AIAdapter  # noqa: E402
from app.services.output_validator import validate_ai_workout_payload  # noqa: E402
from app.services.recommendation_engine import AIRecommendationError, generate_recommendation  # noqa: E402


@pytest.fixture(autouse=True)
def reset_db(monkeypatch):
    """Reset data and replace network inference with a Gemini-shaped response."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed_demo_profile()

    async def fake_gemini_response(_self, _system, user_prompt, history=None, json_mode=False):
        if not json_mode:
            if any(word in user_prompt.lower() for word in ("snack", "food", "meal", "protein")):
                return "A budget post-workout option is banana with roasted chana for carbs and protein."
            return "Welcome to FitMate AI! What would you like to know about your workout, exercise, nutrition, or progress today?"

        request = json.loads(user_prompt)
        library = request["safe_movement_library"]
        # Pick reviewed movements supplied to the model, so the returned JSON mirrors
        # the production contract without calling the external service.
        selected = library[:3]
        equipment = request["today_context"]["allowed_equipment"]
        if "dumbbells" in equipment:
            dumbbell_move = next(
                (item for item in library if item["equipment_used"] == "dumbbells"), None
            )
            if dumbbell_move and dumbbell_move not in selected:
                selected[-1] = dumbbell_move
        exercises = []
        for index, item in enumerate(selected):
            exercises.append(
                {
                    "id": item["id"],
                    "name": item["name"],
                    "phase": item["phase"],
                    "duration_or_reps": item["default_reps"],
                    "estimated_minutes": 3,
                    "sets": 2,
                    "rest_seconds": 30,
                    "target_muscle": item["target_muscle"],
                    "equipment_used": item["equipment_used"],
                    "instruction": "Move slowly with controlled form.",
                    "easier_variant": "Reduce the range of motion and slow down.",
                }
            )
        return json.dumps(
            {
                "title": "Gemini Personalised Workout",
                "duration_minutes": min(request["today_context"]["available_minutes"], 12),
                "exercises": exercises,
                "explanation": "A Gemini-authored plan matched to the saved goal and today’s constraints.",
            }
        )

    monkeypatch.setattr(AIAdapter, "generate_text", fake_gemini_response)
    yield


client = TestClient(app)


def test_health_endpoint():
    """Health endpoint returns non-sensitive runtime status."""
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "safety_disclaimer" in body


def test_database_url_normalization_supports_sqlite_and_psycopg_v3():
    """Local SQLite remains unchanged and standard Supabase URLs select psycopg v3."""
    sqlite_url = "sqlite:///./fitmate.db"
    assert Settings(fitmate_database_url=sqlite_url).database_url == sqlite_url
    assert Settings(fitmate_database_url=sqlite_url).is_sqlite is True

    for raw_url in (
        "postgres://user:password@db.example.com:5432/postgres",
        "postgresql://user:password@db.example.com:5432/postgres",
    ):
        normalized = Settings(fitmate_database_url=raw_url).database_url
        assert normalized.startswith("postgresql+psycopg://")
        postgres_engine = create_engine(normalized)
        assert postgres_engine.dialect.name == "postgresql"
        assert postgres_engine.dialect.driver == "psycopg"
        postgres_engine.dispose()


def test_cors_origins_parse_comma_separated_development_and_production_values():
    """Configured frontend origins retain local support and accept a deployment origin."""
    origins = Settings(
        fitmate_cors_origins="http://localhost:5173, https://frontend.example.com ,"
    ).cors_origins_list
    assert origins == ["http://localhost:5173", "https://frontend.example.com"]


def test_all_database_tables_compile_for_postgresql():
    """Validate schema generation for PostgreSQL without requiring Supabase credentials."""
    dialect = postgresql.dialect()
    for table in Base.metadata.sorted_tables:
        statement = str(CreateTable(table).compile(dialect=dialect))
        assert f"CREATE TABLE {table.name}" in statement


def test_scenario_1_20min_hostel_no_equipment():
    """Scenario 1: 20-minute workout, hostel environment, no equipment."""
    profile_resp = client.post(
        "/api/profiles",
        json={
            "display_name": "Riya",
            "fitness_goal": "fat_loss",
            "experience_level": "beginner",
            "dietary_preference": "vegetarian",
        },
    )
    assert profile_resp.status_code == 201
    user_id = profile_resp.json()["user_id"]

    rec_resp = client.post(
        "/api/recommendations",
        json={
            "user_id": user_id,
            "available_minutes": 20,
            "energy_level": "medium",
            "environment": "hostel",
            "equipment": ["none"],
        },
    )
    assert rec_resp.status_code == 201
    data = rec_resp.json()
    assert data["duration_minutes"] <= 20
    assert len(data["exercises"]) >= 2
    assert all(ex["equipment_used"] == "none" for ex in data["exercises"])
    assert "safety_disclaimer" in data


def test_scenario_2_different_time_and_equipment():
    """Scenario 2: 35-minute gym workout with dumbbells."""
    profiles = client.get("/api/profiles").json()
    user_id = profiles[0]["user_id"]

    rec_resp = client.post(
        "/api/recommendations",
        json={
            "user_id": user_id,
            "available_minutes": 35,
            "energy_level": "high",
            "environment": "gym",
            "equipment": ["dumbbells"],
        },
    )
    assert rec_resp.status_code == 201
    data = rec_resp.json()
    assert data["duration_minutes"] <= 35
    assert any(ex["equipment_used"] in ("dumbbells", "none") for ex in data["exercises"])
    assert any(ex["equipment_used"] == "dumbbells" for ex in data["exercises"])


def test_scenario_3_missing_required_input():
    """Scenario 3: Missing required fields return 422 validation error."""
    resp = client.post(
        "/api/recommendations",
        json={"user_id": 1, "available_minutes": 20},
    )
    assert resp.status_code == 422


def test_scenario_4_invalid_duration_value():
    """Scenario 4: Unsupported duration (<5 or >120) is rejected cleanly."""
    resp = client.post(
        "/api/recommendations",
        json={
            "user_id": 1,
            "available_minutes": 250,
            "energy_level": "medium",
            "environment": "home",
            "equipment": ["none"],
        },
    )
    assert resp.status_code == 422


def test_scenario_5_ai_provider_failure_does_not_create_rules_plan():
    """A failed Gemini call must not silently create a rule-authored workout plan."""

    class FailingAdapter(AIAdapter):
        def __init__(self):
            super().__init__(
                Settings(
                    fitmate_ai_provider="gemini",
                    fitmate_ai_api_key="dummy-test-key",
                )
            )

        async def generate_text(self, system_prompt, user_prompt, history=None, json_mode=False):
            return None

    import asyncio
    from app.database import SessionLocal
    from app.models import DailyContext, UserProfile

    with SessionLocal() as db:
        profile = db.get(UserProfile, 1)
        ctx = DailyContext(
            user_id=1,
            available_minutes=20,
            energy_level="low",
            environment="hostel",
            equipment_json=json.dumps(["none"]),
        )
        db.add(ctx)
        db.commit()
        db.refresh(ctx)

        with pytest.raises(AIRecommendationError, match="Gemini did not return a plan"):
            asyncio.run(generate_recommendation(profile, ctx, ai_adapter=FailingAdapter()))


def test_scenario_6_malformed_or_violating_ai_output_rejected():
    """Scenario 6: Output validator rejects malformed JSON, excessive time, or unavailable equipment."""
    assert validate_ai_workout_payload("not json at all", 20, ["none"]) is None

    over_time_payload = json.dumps(
        {
            "title": "Too Long",
            "duration_minutes": 45,
            "explanation": "Exceeds 15 min limit.",
            "exercises": [
                {
                    "id": "ex1",
                    "name": "Squats",
                    "phase": "main",
                    "duration_or_reps": "15 reps",
                    "estimated_minutes": 45,
                    "sets": 3,
                    "rest_seconds": 30,
                    "target_muscle": "Legs",
                    "equipment_used": "none",
                    "instruction": "Squat.",
                    "easier_variant": "Half squat.",
                }
            ],
        }
    )
    assert validate_ai_workout_payload(over_time_payload, 15, ["none"]) is None

    wrong_eq_payload = json.dumps(
        {
            "title": "Barbell Session",
            "duration_minutes": 15,
            "explanation": "Uses equipment user lacks.",
            "exercises": [
                {
                    "id": "ex1",
                    "name": "Dumbbell Press",
                    "phase": "main",
                    "duration_or_reps": "10 reps",
                    "estimated_minutes": 5,
                    "sets": 2,
                    "rest_seconds": 30,
                    "target_muscle": "Shoulders",
                    "equipment_used": "dumbbells",
                    "instruction": "Press.",
                    "easier_variant": "Wall pushup.",
                }
            ],
        }
    )
    assert validate_ai_workout_payload(wrong_eq_payload, 15, ["none"]) is None
    assert validate_ai_workout_payload(
        json.dumps(
            {
                "title": "Unknown movement",
                "duration_minutes": 5,
                "explanation": "Uses an unreviewed movement.",
                "exercises": [
                    {
                        "id": "not_in_library",
                        "name": "Unknown movement",
                        "phase": "main",
                        "duration_or_reps": "10 reps",
                        "estimated_minutes": 5,
                        "sets": 1,
                        "rest_seconds": 20,
                        "target_muscle": "Full body",
                        "equipment_used": "none",
                        "instruction": "Move.",
                        "easier_variant": "Move less.",
                    }
                ],
            }
        ),
        15,
        ["none"],
        allowed_exercise_ids={"known_exercise"},
    ) is None


def test_scenario_7_modify_completion_and_chatbot_flow():
    """Scenario 7: Review/modify workout, record completion, check summary, and chat with coach."""
    rec = client.post(
        "/api/recommendations",
        json={
            "user_id": 1,
            "available_minutes": 20,
            "energy_level": "medium",
            "environment": "hostel",
            "equipment": ["none"],
        },
    ).json()
    rec_id = rec["recommendation_id"]

    # Modify: swap an exercise
    swap_resp = client.post(
        f"/api/recommendations/{rec_id}/modify",
        json={"action": "swap", "exercise_id": rec["exercises"][1]["id"]},
    )
    assert swap_resp.status_code == 200

    # Modify: easier mode
    easier_resp = client.post(
        f"/api/recommendations/{rec_id}/modify",
        json={"action": "easier"},
    )
    assert easier_resp.status_code == 200
    assert easier_resp.json()["source"] == "gemini_ai"

    # Chatbot interaction (workout + nutrition + safety guardrail)
    chat1 = client.post(
        "/api/chat",
        json={
            "user_id": 1,
            "recommendation_id": rec_id,
            "message": "Suggest a budget hostel post-workout snack",
        },
    )
    assert chat1.status_code == 201
    assert "protein" in chat1.json()["content"].lower()

    chat2 = client.post(
        "/api/chat",
        json={
            "user_id": 1,
            "recommendation_id": rec_id,
            "message": "I feel sharp pain and dizziness",
        },
    )
    assert chat2.status_code == 201
    assert "consult a doctor" in chat2.json()["content"].lower()

    # Record completion
    comp_resp = client.post(
        "/api/completions",
        json={
            "user_id": 1,
            "recommendation_id": rec_id,
            "status": "completed",
            "perceived_effort": 3,
            "notes": "Felt great in hostel room.",
        },
    )
    assert comp_resp.status_code == 201
    assert comp_resp.json()["status"] == "completed"

    # Verify activity summary
    summary = client.get("/api/completions/1").json()
    assert summary["completed_count"] == 1
    assert summary["total_minutes"] == easier_resp.json()["duration_minutes"]
    assert len(summary["recent_completions"]) == 1
