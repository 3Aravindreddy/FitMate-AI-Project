"""Student profile and fitness goal routes."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import UserProfile
from ..schemas import ProfileCreate, ProfileResponse, ProfileUpdate

router = APIRouter(prefix="/api/profiles", tags=["profiles"])


@router.get("", response_model=List[ProfileResponse])
def list_profiles(db: Session = Depends(get_db)) -> List[UserProfile]:
    """Return all saved student profiles ordered by newest first."""
    return list(db.scalars(select(UserProfile).order_by(UserProfile.user_id.asc())).all())


@router.get("/{user_id}", response_model=ProfileResponse)
def get_profile(user_id: int, db: Session = Depends(get_db)) -> UserProfile:
    """Return one profile so the frontend can validate a saved browser session."""
    profile = db.get(UserProfile, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")
    return profile


@router.post("", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def create_profile(payload: ProfileCreate, db: Session = Depends(get_db)) -> UserProfile:
    """Create a new student profile and fitness goal."""
    profile = UserProfile(
        display_name=payload.display_name,
        fitness_goal=payload.fitness_goal,
        experience_level=payload.experience_level,
        dietary_preference=payload.dietary_preference,
        user_type=payload.user_type,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.patch("/{user_id}", response_model=ProfileResponse)
def update_profile(
    user_id: int,
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
) -> UserProfile:
    """Update profile fields or active fitness goal."""
    profile = db.get(UserProfile, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")

    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)
    return profile
