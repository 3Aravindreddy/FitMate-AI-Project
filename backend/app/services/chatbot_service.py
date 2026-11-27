"""Context-aware Gemini chat coach with strict FitMate scope guardrails."""

import json
from typing import List, Optional, Tuple

from ..models import ChatMessage, DailyContext, Recommendation, UserProfile
from ..schemas import SAFETY_DISCLAIMER
from .ai_adapter import AIAdapter

MEDICAL_RED_FLAGS = (
    "chest pain",
    "dizzy",
    "dizziness",
    "faint",
    "shortness of breath",
    "fracture",
    "sprain",
    "diagnose",
    "medicine",
    "medication",
    "prescription",
    "sharp pain",
    "injury",
)

AI_UNAVAILABLE_REPLY = (
    "FitMate AI Coach is temporarily unavailable. Please try your fitness or wellness question again in a moment."
)

OUT_OF_SCOPE_REPLY = (
    "That is outside FitMate AI's fitness and wellness scope. "
    "Ask me about your workout, plan, exercise form, nutrition, or progress."
)

_FITMATE_TOPIC_WORDS = (
    "fitmate", "workout", "work out", "exercise", "training", "plan", "gym", "fitness",
    "form", "sets", "reps", "warmup", "cooldown", "stretch", "recovery", "rest", "sleep",
    "nutrition", "food", "meal", "diet", "protein", "hydration", "water", "calorie", "progress",
    "goal", "weight", "strength", "stamina", "mobility", "hostel", "equipment", "motivation",
)
_GREETING_WORDS = ("hi", "hello", "hey", "good morning", "good afternoon", "good evening")


def _is_fitmate_scope(message: str) -> bool:
    """Allow greetings and fitness-app requests before they reach the model."""
    normalized = " ".join(message.lower().replace(",", " ").split()).strip("!.? ")
    is_greeting = any(normalized == word or normalized.startswith(f"{word} ") for word in _GREETING_WORDS)
    return is_greeting or any(word in normalized for word in _FITMATE_TOPIC_WORDS)


def _offline_coach_reply(
    user_message: str,
    profile: UserProfile,
    context: Optional[DailyContext],
    recommendation: Optional[Recommendation],
) -> str:
    """Deterministic intent-based coach response when external AI is unavailable."""
    text = user_message.lower()

    if any(flag in text for flag in MEDICAL_RED_FLAGS):
        return (
            "Please pause exercising right away if you feel pain, dizziness, or injury symptoms. "
            "FitMate AI provides general student wellness suggestions only and cannot diagnose medical "
            "conditions or prescribe treatment — please consult a doctor or campus health center."
        )

    if any(k in text for k in ("diet", "food", "meal", "protein", "budget", "hostel", "mess", "eat", "nutrition")):
        diet = profile.dietary_preference.replace("_", " ")
        return (
            f"Budget-friendly student fuel ({diet} preference): pair affordable protein + complex carbs "
            "after your session—such as roasted chana/peanuts, paneer or tofu bhurji, boiled eggs (if included), "
            "dal-chawal with curd, sprouts chaat, or banana + peanut butter oats. Hydrate with 1–2 glasses of water."
        )

    if any(k in text for k in ("swap", "replace", "change", "alternative", "hard", "difficult", "easier", "tired")):
        if recommendation:
            exercises = json.loads(recommendation.exercises_json)
            main_ex = next((e for e in exercises if e["phase"] == "main"), exercises[0])
            return (
                f"No problem! For '{main_ex['name']}', you can immediately switch to its easier variation: "
                f"{main_ex['easier_variant']}. You can also click 'Make Easier' or 'Swap Exercise' right on your "
                "workout card so your saved plan updates automatically."
            )
        return (
            "If today's energy feels low, reduce sets from 3 to 1–2, add 15 seconds rest, or use incline/wall "
            "variations. Submit your current energy level on the Daily Context form for a gentler routine."
        )

    if any(k in text for k in ("quiet", "noise", "roommate", "hostel", "jump")):
        return (
            "In hostel mode, FitMate automatically filters out loud jumping exercises! Stick to controlled "
            "tempo squats, wall/desk incline push-ups, glute bridges, planks, and step-out jacks on a mat or rug."
        )

    if recommendation:
        exercises = json.loads(recommendation.exercises_json)
        names = ", ".join(e["name"] for e in exercises[:4])
        env_info = f"{context.environment}, {context.available_minutes} min, {context.energy_level} energy" if context else "today's context"
        return (
            f"Your active plan '{recommendation.title}' ({env_info}) includes: {names}. "
            "Focus on clean form and steady nasal breathing. Ask me about swapping any exercise, making it easier, "
            "or budget post-workout hostel snacks!"
        )

    return (
        f"Hi {profile.display_name}! Your goal is set to {profile.fitness_goal.replace('_', ' ')}. "
        "Head to Daily Context to generate today's tailored workout, or ask me about hostel workouts, "
        "exercise form, or budget-friendly student nutrition."
    )


async def generate_chat_reply(
    user_message: str,
    profile: UserProfile,
    context: Optional[DailyContext],
    recommendation: Optional[Recommendation],
    recent_messages: List[ChatMessage],
    ai_adapter: Optional[AIAdapter] = None,
) -> Tuple[str, str]:
    """Produce a Gemini coach reply constrained to FitMate wellness topics."""
    if any(flag in user_message.lower() for flag in MEDICAL_RED_FLAGS):
        return _offline_coach_reply(user_message, profile, context, recommendation), "rules_fallback"

    if not _is_fitmate_scope(user_message):
        return OUT_OF_SCOPE_REPLY, "scope_guard"

    adapter = ai_adapter or AIAdapter()
    if not adapter.settings.has_external_ai:
        return AI_UNAVAILABLE_REPLY, "ai_unavailable"

    context_bits = {
        "member_name": profile.display_name,
        "user_type": profile.user_type,
        "fitness_goal": profile.fitness_goal,
        "experience_level": profile.experience_level,
        "dietary_preference": profile.dietary_preference,
    }
    if context:
        context_bits["today"] = {
            "available_minutes": context.available_minutes,
            "energy_level": context.energy_level,
            "environment": context.environment,
            "equipment": json.loads(context.equipment_json),
        }
    if recommendation:
        context_bits["active_workout"] = {
            "title": recommendation.title,
            "duration_minutes": recommendation.duration_minutes,
            "exercises": [e["name"] for e in json.loads(recommendation.exercises_json)],
        }

    system_prompt = (
        "You are FitMate AI Coach, a welcoming conversational assistant inside the FitMate fitness app. "
        "For greetings such as 'hi', 'hello', or 'good morning', warmly greet the member by name and ask what they "
        "would like to know about their workout, plan, exercise, food, recovery or progress. "
        "Answer only FitMate-related topics: using the app, personalised workout plans, exercise form and substitutions, "
        "training pace, general wellness recovery, budget-friendly nutrition, habits and motivation. Use the saved member "
        "context when it is helpful. Do not answer coding, politics, news, entertainment, homework, or any unrelated topic. "
        f"For an out-of-scope request, respond with exactly: '{OUT_OF_SCOPE_REPLY}' "
        f"Safety boundary: {SAFETY_DISCLAIMER} Never diagnose medical conditions or prescribe treatments. "
        "Keep allowed answers friendly, useful and under 120 words.\n"
        f"Saved member and workout context (never mention private data unnecessarily): {json.dumps(context_bits)}"
    )
    history = [{"role": m.role, "content": m.content} for m in recent_messages[-8:]]
    ai_reply = await adapter.generate_text(system_prompt, user_message, history=history, json_mode=False)

    if ai_reply:
        return ai_reply, "gemini_ai"
    return AI_UNAVAILABLE_REPLY, "ai_unavailable"
