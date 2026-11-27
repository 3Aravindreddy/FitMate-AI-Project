"""Workout completion tracking and activity summary routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Recommendation, UserProfile, WorkoutCompletion
from ..schemas import ActivitySummaryResponse, CompletionCreate, CompletionResponse

router = APIRouter(prefix="/api/completions", tags=["completions"])


def _to_completion_response(comp: WorkoutCompletion) -> CompletionResponse:
    """Serialize completion with joined workout details."""
    return CompletionResponse(
        completion_id=comp.completion_id,
        user_id=comp.user_id,
        recommendation_id=comp.recommendation_id,
        workout_title=comp.recommendation.title,
        duration_minutes=comp.recommendation.duration_minutes,
        status=comp.status,  # type: ignore[arg-type]
        perceived_effort=comp.perceived_effort,
        notes=comp.notes,
        completed_at=comp.completed_at,
    )


@router.post("", response_model=CompletionResponse, status_code=status.HTTP_201_CREATED)
def record_completion(payload: CompletionCreate, db: Session = Depends(get_db)) -> CompletionResponse:
    """Record completion for a recommendation, preventing duplicate rows."""
    profile = db.get(UserProfile, payload.user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")

    rec = db.get(Recommendation, payload.recommendation_id)
    if not rec or rec.user_id != payload.user_id:
        raise HTTPException(status_code=404, detail="Recommendation not found for this user.")

    existing = db.scalar(
        select(WorkoutCompletion).where(WorkoutCompletion.recommendation_id == payload.recommendation_id)
    )
    if existing:
        existing.status = payload.status
        existing.perceived_effort = payload.perceived_effort
        existing.notes = payload.notes.strip()
        db.commit()
        db.refresh(existing)
        return _to_completion_response(existing)

    completion = WorkoutCompletion(
        user_id=payload.user_id,
        recommendation_id=payload.recommendation_id,
        status=payload.status,
        perceived_effort=payload.perceived_effort,
        notes=payload.notes.strip(),
    )
    db.add(completion)
    db.commit()
    db.refresh(completion)
    return _to_completion_response(completion)


@router.get("/{user_id}", response_model=ActivitySummaryResponse)
def get_activity_summary(user_id: int, db: Session = Depends(get_db)) -> ActivitySummaryResponse:
    """Return completion metrics and recent activity history for a student."""
    profile = db.get(UserProfile, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")

    completions = list(
        db.scalars(
            select(WorkoutCompletion)
            .where(WorkoutCompletion.user_id == user_id)
            .order_by(WorkoutCompletion.completed_at.desc())
        ).all()
    )

    completed_only = [c for c in completions if c.status == "completed"]
    total_minutes = sum(
        c.recommendation.duration_minutes
        for c in completions
        if c.status in ("completed", "partial")
    )

    return ActivitySummaryResponse(
        user_id=user_id,
        total_workouts=len(completions),
        completed_count=len(completed_only),
        total_minutes=total_minutes,
        recent_completions=[_to_completion_response(c) for c in completions[:20]],
    )
