"""Daily context submission, workout recommendation, and modification routes."""

import json
from typing import Set

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import DailyContext, Recommendation, UserProfile, WorkoutCompletion
from ..schemas import (
    DailyContextInput,
    ExerciseItem,
    ModifyRecommendationRequest,
    RecommendationResponse,
)
from ..services.recommendation_engine import AIRecommendationError, generate_recommendation

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


def _serialize_recommendation(rec: Recommendation, ctx: DailyContext) -> RecommendationResponse:
    """Build RecommendationResponse from ORM objects."""
    exercises = [ExerciseItem(**item) for item in json.loads(rec.exercises_json)]
    equipment = json.loads(ctx.equipment_json)
    return RecommendationResponse(
        recommendation_id=rec.recommendation_id,
        user_id=rec.user_id,
        context_id=rec.context_id,
        title=rec.title,
        duration_minutes=rec.duration_minutes,
        exercises=exercises,
        explanation=rec.explanation,
        source=rec.source,  # type: ignore[arg-type]
        context_summary={
            "available_minutes": ctx.available_minutes,
            "energy_level": ctx.energy_level,
            "environment": ctx.environment,
            "equipment": equipment,
        },
        created_at=rec.created_at,
        is_completed=rec.completion is not None and rec.completion.status == "completed",
    )


def _recent_exercise_ids(db: Session, user_id: int) -> Set[str]:
    """Collect exercise IDs from the user's last 3 completed workouts for variety."""
    rows = db.scalars(
        select(Recommendation)
        .join(WorkoutCompletion, WorkoutCompletion.recommendation_id == Recommendation.recommendation_id)
        .where(Recommendation.user_id == user_id)
        .order_by(WorkoutCompletion.completed_at.desc())
        .limit(3)
    ).all()
    ids: Set[str] = set()
    for row in rows:
        for ex in json.loads(row.exercises_json):
            if ex.get("phase") == "main":
                ids.add(ex["id"])
    return ids


@router.post("", response_model=RecommendationResponse, status_code=status.HTTP_201_CREATED)
async def create_recommendation(
    payload: DailyContextInput,
    db: Session = Depends(get_db),
) -> RecommendationResponse:
    """Validate daily context and generate a tailored workout recommendation."""
    profile = db.get(UserProfile, payload.user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")

    context = DailyContext(
        user_id=payload.user_id,
        available_minutes=payload.available_minutes,
        energy_level=payload.energy_level,
        environment=payload.environment,
        equipment_json=json.dumps(payload.equipment),
    )
    db.add(context)
    db.flush()

    recent_ids = _recent_exercise_ids(db, payload.user_id)
    try:
        title, duration, exercises, explanation, source = await generate_recommendation(
            profile=profile,
            context=context,
            recent_exercise_ids=recent_ids,
        )
    except AIRecommendationError as exc:
        db.rollback()
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    rec = Recommendation(
        user_id=profile.user_id,
        context_id=context.context_id,
        title=title,
        duration_minutes=duration,
        exercises_json=json.dumps([ex.model_dump() for ex in exercises]),
        explanation=explanation,
        source=source,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    db.refresh(context)
    return _serialize_recommendation(rec, context)


@router.get("/latest/{user_id}", response_model=RecommendationResponse)
def get_latest_recommendation(user_id: int, db: Session = Depends(get_db)) -> RecommendationResponse:
    """Fetch the most recent recommendation for a student."""
    rec = db.scalar(
        select(Recommendation)
        .where(Recommendation.user_id == user_id)
        .order_by(Recommendation.recommendation_id.desc())
        .limit(1)
    )
    if not rec:
        raise HTTPException(status_code=404, detail="No recommendations found for this profile yet.")
    return _serialize_recommendation(rec, rec.context)


@router.post("/{recommendation_id}/modify", response_model=RecommendationResponse)
async def modify_recommendation(
    recommendation_id: int,
    payload: ModifyRecommendationRequest,
    db: Session = Depends(get_db),
) -> RecommendationResponse:
    """Modify ('easier', 'swap') or 'regenerate' a recommendation within constraints."""
    rec = db.get(Recommendation, recommendation_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found.")

    if rec.completion and rec.completion.status == "completed":
        raise HTTPException(
            status_code=409,
            detail="Completed workouts are locked. Generate a new daily workout instead.",
        )

    ctx = rec.context
    profile = rec.user

    current_plan = json.loads(rec.exercises_json)
    target = next((ex for ex in current_plan if ex.get("id") == payload.exercise_id), None)
    change_request: dict[str, object] = {
        "action": payload.action,
        "instruction": {
            "easier": "Make the full plan noticeably gentler: reduce volume or intensity and choose easier variations.",
            "swap": "Replace the requested exercise with a safe, different movement; retain a balanced full plan.",
            "regenerate": "Create a fresh, meaningfully different plan and avoid the current main exercises where possible.",
        }[payload.action],
        "current_plan": current_plan,
    }
    if target:
        change_request["exercise_to_replace"] = target

    current_main_ids = {ex["id"] for ex in current_plan if ex.get("phase") == "main"}
    try:
        title, duration, exercises, explanation, source = await generate_recommendation(
            profile=profile,
            context=ctx,
            exclude_ids=current_main_ids if payload.action == "regenerate" else None,
            change_request=change_request,
        )
    except AIRecommendationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    rec.title = title
    rec.duration_minutes = duration
    rec.exercises_json = json.dumps([ex.model_dump() for ex in exercises])
    rec.explanation = explanation
    rec.source = source

    db.commit()
    db.refresh(rec)
    return _serialize_recommendation(rec, ctx)
