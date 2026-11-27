"""Gemini-authored workout plans with server-side safety validation."""

import json
from typing import Dict, List, Optional, Set, Tuple

from ..models import DailyContext, UserProfile
from ..schemas import ExerciseItem
from .ai_adapter import AIAdapter
from .context_validator import filter_exercises_by_constraints
from .output_validator import validate_ai_workout_payload

class AIRecommendationError(RuntimeError):
    """Raised when Gemini cannot produce a valid plan for a request."""


async def generate_recommendation(
    profile: UserProfile,
    context: DailyContext,
    recent_exercise_ids: Optional[Set[str]] = None,
    exclude_ids: Optional[Set[str]] = None,
    change_request: Optional[Dict[str, object]] = None,
    ai_adapter: Optional[AIAdapter] = None,
) -> Tuple[str, int, List[ExerciseItem], str, str]:
    """Ask Gemini to author a personalised plan from saved fitness context.

    The model authors every returned plan, including plans requested through the
    easier, swap, and regenerate controls. The local code only supplies safe
    constraints and rejects invalid model output; it never writes a replacement
    workout itself.
    """
    adapter = ai_adapter or AIAdapter()
    if not adapter.settings.has_external_ai:
        raise AIRecommendationError(
            "Gemini planning is not configured. Add FITMATE_AI_API_KEY to the root .env file."
        )

    equipment = json.loads(context.equipment_json)
    recent_ids = sorted(recent_exercise_ids or set())
    excluded_ids = sorted(exclude_ids or set())
    safe_movement_library = [
        {
            "id": exercise["id"],
            "name": exercise["name"],
            "phase": exercise["phase"],
            "equipment_used": exercise["equipment"],
            "target_muscle": exercise["target_muscle"],
            "default_reps": exercise["duration_or_reps"],
        }
        for exercise in filter_exercises_by_constraints(context.environment, equipment)
    ]

    system_prompt = (
        "You are FitMate AI, a safe adaptive workout planner for students and employees. "
        "You are the sole author of the workout; do not describe a template or suggest that the user choose. "
        "Return ONLY one valid JSON object with exactly: title, duration_minutes, exercises, explanation. "
        "Each exercise object must include: id, name, phase (warmup|main|cooldown), duration_or_reps, "
        "estimated_minutes, sets, rest_seconds, target_muscle, equipment_used, instruction, easier_variant. "
        "Create a realistic 3-6 exercise session within the supplied time limit. Select movements only from "
        "safe_movement_library and preserve their id, name, phase, equipment_used and target_muscle. "
        "Personalise volume, pace and explanation using the saved user profile and today's constraints. "
        "For a change request, return a complete replacement plan that follows the request while retaining all safety constraints. "
        "Never diagnose, treat injury, prescribe medicine, or advise continuing through pain."
    )
    user_prompt = json.dumps(
        {
            "saved_user_profile": {
                "display_name": profile.display_name,
                "user_type": profile.user_type,
                "fitness_goal": profile.fitness_goal,
                "experience_level": profile.experience_level,
                "dietary_preference": profile.dietary_preference,
            },
            "today_context": {
                "available_minutes": context.available_minutes,
                "energy_level": context.energy_level,
                "environment": context.environment,
                "allowed_equipment": equipment,
            },
            "variety_preferences": {
                "recently_completed_exercise_ids": recent_ids,
                "avoid_for_this_regeneration": excluded_ids,
            },
            "plan_change_request": change_request,
            "safe_movement_library": safe_movement_library,
        }
    )

    raw_ai = await adapter.generate_text(system_prompt, user_prompt, json_mode=True)
    if not raw_ai:
        raise AIRecommendationError(
            adapter.last_error or "Gemini did not return a plan. Please try again in a moment."
        )

    validated = validate_ai_workout_payload(
        raw_ai,
        context.available_minutes,
        equipment,
        allowed_exercise_ids={exercise["id"] for exercise in safe_movement_library},
    )
    if not validated:
        raise AIRecommendationError("Gemini returned an invalid plan. Please generate a new plan.")

    ai_title, ai_duration, ai_exercises, ai_explanation = validated
    return ai_title, ai_duration, ai_exercises, ai_explanation, "gemini_ai"


