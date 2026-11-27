"""Strict validation of AI-generated workout responses against schema and constraints."""

import json
import re
from typing import Dict, List, Optional, Tuple

from pydantic import ValidationError

from ..schemas import ExerciseItem
from .context_validator import allowed_equipment_set

UNSAFE_TERMS = ("diagnose", "prescription", "cure", "treat injury", "ignore pain", "push through sharp pain")


def _extract_json_block(raw_text: str) -> Optional[dict]:
    """Parse raw JSON or fenced ```json``` block safely."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


def validate_ai_workout_payload(
    raw_text: str,
    available_minutes: int,
    equipment: List[str],
    allowed_exercise_ids: Optional[set[str]] = None,
) -> Optional[Tuple[str, int, List[ExerciseItem], str]]:
    """Validate structure, time budget, equipment constraints, and safety of AI output.

    ``allowed_exercise_ids`` is supplied by the planner from the safe movement
    library. It prevents a model response from introducing an unreviewed exercise.
    """
    parsed = _extract_json_block(raw_text)
    if not parsed:
        return None

    title = str(parsed.get("title", "")).strip()
    explanation = str(parsed.get("explanation", "")).strip()
    duration_minutes = parsed.get("duration_minutes")
    raw_exercises = parsed.get("exercises")

    if not title or not explanation or not isinstance(raw_exercises, list) or not raw_exercises:
        return None

    combined_text = f"{title} {explanation}".lower()
    if any(term in combined_text for term in UNSAFE_TERMS):
        return None

    if not isinstance(duration_minutes, (int, float)) or duration_minutes <= 0:
        return None
    if int(round(duration_minutes)) > available_minutes:
        return None

    allowed_eq = allowed_equipment_set(equipment)
    validated_exercises: List[ExerciseItem] = []

    for idx, item in enumerate(raw_exercises):
        if not isinstance(item, dict):
            return None
        try:
            ex = ExerciseItem(
                id=str(item.get("id") or f"ai_ex_{idx + 1}"),
                name=str(item["name"]).strip(),
                phase=item.get("phase", "main"),
                duration_or_reps=str(item["duration_or_reps"]).strip(),
                estimated_minutes=float(item.get("estimated_minutes", 3.0)),
                sets=int(item.get("sets", 2)),
                rest_seconds=int(item.get("rest_seconds", 25)),
                target_muscle=str(item.get("target_muscle", "Full Body")).strip(),
                equipment_used=item.get("equipment_used", "none"),
                instruction=str(item.get("instruction", "Move with control and steady breathing.")).strip(),
                easier_variant=str(item.get("easier_variant", "Reduce range of motion and slow tempo.")).strip(),
            )
        except (KeyError, TypeError, ValueError, ValidationError):
            return None

        if allowed_exercise_ids is not None and ex.id not in allowed_exercise_ids:
            return None
        if ex.equipment_used not in allowed_eq:
            return None
        validated_exercises.append(ex)

    total_est = sum(ex.estimated_minutes for ex in validated_exercises)
    if total_est > available_minutes + 1.5:
        return None

    clamped_duration = max(5, min(available_minutes, int(round(duration_minutes))))
    return title[:120], clamped_duration, validated_exercises, explanation[:600]
