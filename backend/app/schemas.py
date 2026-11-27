"""Pydantic v2 schemas for input validation, AI contracts, and API responses."""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

FitnessGoal = Literal["fat_loss", "strength", "stamina", "mobility", "general_fitness"]
ExperienceLevel = Literal["beginner", "intermediate"]
DietaryPreference = Literal["no_preference", "vegetarian", "non_vegetarian", "eggetarian", "vegan"]
UserType = Literal["student", "employee"]
EnergyLevel = Literal["low", "medium", "high"]
EnvironmentType = Literal["hostel", "home", "campus", "gym"]
EquipmentItem = Literal["none", "mat", "dumbbells", "resistance_band", "pullup_bar"]
CompletionStatus = Literal["completed", "partial", "skipped"]
ModifyAction = Literal["easier", "swap", "regenerate"]

SAFETY_DISCLAIMER = (
    "General wellness guidance only — not medical advice. Stop immediately if you feel "
    "sharp pain, dizziness, or unusual discomfort, and consult a qualified professional."
)


class ProfileCreate(BaseModel):
    """Payload to create or update a student profile."""

    display_name: str = Field(..., min_length=2, max_length=60)
    fitness_goal: FitnessGoal
    experience_level: ExperienceLevel = "beginner"
    dietary_preference: DietaryPreference = "no_preference"
    user_type: UserType = "student"

    @field_validator("display_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        """Strip whitespace and disallow blank names."""
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Display name must contain at least 2 non-space characters.")
        return cleaned


class ProfileUpdate(BaseModel):
    """Payload to update an existing student profile."""

    display_name: Optional[str] = Field(default=None, min_length=2, max_length=60)
    fitness_goal: Optional[FitnessGoal] = None
    experience_level: Optional[ExperienceLevel] = None
    dietary_preference: Optional[DietaryPreference] = None
    user_type: Optional[UserType] = None


class ProfileResponse(BaseModel):
    """Serialized student profile."""

    model_config = ConfigDict(from_attributes=True)

    user_id: int
    display_name: str
    fitness_goal: FitnessGoal
    experience_level: ExperienceLevel
    dietary_preference: DietaryPreference
    user_type: UserType
    created_at: datetime


class SignUpRequest(ProfileCreate):
    """Account and starter wellness profile created in a single transaction."""

    email: str = Field(..., min_length=5, max_length=254)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if "@" not in cleaned or cleaned.startswith("@") or cleaned.endswith("@"):
            raise ValueError("Please enter a valid email address.")
        return cleaned


class LoginRequest(BaseModel):
    """Existing account login payload."""

    email: str = Field(..., min_length=5, max_length=254)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class AuthResponse(BaseModel):
    """Non-sensitive account response returned after sign-up or login."""

    profile: ProfileResponse
    email: str


class DailyContextInput(BaseModel):
    """Validated daily situational context submitted by a student."""

    user_id: int = Field(..., ge=1)
    available_minutes: int = Field(..., ge=5, le=120)
    energy_level: EnergyLevel
    environment: EnvironmentType
    equipment: List[EquipmentItem] = Field(..., min_length=1)

    @field_validator("equipment")
    @classmethod
    def normalize_equipment(cls, items: List[EquipmentItem]) -> List[EquipmentItem]:
        """Deduplicate equipment and handle 'none' consistently."""
        unique = list(dict.fromkeys(items))
        if "none" in unique and len(unique) > 1:
            unique = [item for item in unique if item != "none"]
        return unique


class ExerciseItem(BaseModel):
    """Single exercise inside a workout plan."""

    id: str
    name: str
    phase: Literal["warmup", "main", "cooldown"]
    duration_or_reps: str
    estimated_minutes: float = Field(..., gt=0, le=60)
    sets: int = Field(default=1, ge=1, le=6)
    rest_seconds: int = Field(default=20, ge=0, le=180)
    target_muscle: str
    equipment_used: EquipmentItem = "none"
    instruction: str
    easier_variant: str


class RecommendationResponse(BaseModel):
    """Validated workout recommendation returned to the UI."""

    recommendation_id: int
    user_id: int
    context_id: int
    title: str
    duration_minutes: int
    exercises: List[ExerciseItem]
    explanation: str
    source: Literal["gemini_ai", "ai_hybrid", "rules_fallback"]
    safety_disclaimer: str = SAFETY_DISCLAIMER
    context_summary: dict
    created_at: datetime
    is_completed: bool = False


class ModifyRecommendationRequest(BaseModel):
    """Request to adjust, swap an exercise in, or regenerate a recommendation."""

    action: ModifyAction
    exercise_id: Optional[str] = None


class CompletionCreate(BaseModel):
    """Payload to record workout completion."""

    user_id: int = Field(..., ge=1)
    recommendation_id: int = Field(..., ge=1)
    status: CompletionStatus = "completed"
    perceived_effort: Optional[int] = Field(default=None, ge=1, le=5)
    notes: str = Field(default="", max_length=400)


class CompletionResponse(BaseModel):
    """Serialized completion record with workout metadata."""

    completion_id: int
    user_id: int
    recommendation_id: int
    workout_title: str
    duration_minutes: int
    status: CompletionStatus
    perceived_effort: Optional[int]
    notes: str
    completed_at: datetime


class ActivitySummaryResponse(BaseModel):
    """Aggregated student progress metrics and completion history."""

    user_id: int
    total_workouts: int
    completed_count: int
    total_minutes: int
    recent_completions: List[CompletionResponse]


class ChatRequest(BaseModel):
    """Incoming student message to FitMate AI Coach."""

    user_id: int = Field(..., ge=1)
    recommendation_id: Optional[int] = Field(default=None, ge=1)
    message: str = Field(..., min_length=1, max_length=800)

    @field_validator("message")
    @classmethod
    def clean_message(cls, value: str) -> str:
        """Trim whitespace and reject empty messages."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message cannot be empty.")
        return cleaned


class ChatMessageResponse(BaseModel):
    """Serialized chat message turn."""

    model_config = ConfigDict(from_attributes=True)

    message_id: int
    user_id: int
    recommendation_id: Optional[int]
    role: Literal["user", "assistant"]
    content: str
    source: str
    created_at: datetime
