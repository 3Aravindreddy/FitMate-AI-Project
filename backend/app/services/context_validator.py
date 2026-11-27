"""Exercise catalog loading and hard-constraint filtering."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Set

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "exercises.json"


@lru_cache
def load_exercise_catalog() -> List[Dict]:
    """Load curated exercise dataset from JSON."""
    with DATA_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def allowed_equipment_set(equipment_list: List[str]) -> Set[str]:
    """Return allowed equipment tags including bodyweight ('none')."""
    allowed = set(equipment_list)
    allowed.add("none")
    return allowed


def filter_exercises_by_constraints(
    environment: str,
    equipment: List[str],
    phase: str | None = None,
) -> List[Dict]:
    """Enforce hard environment and equipment constraints on exercises."""
    allowed_eq = allowed_equipment_set(equipment)
    catalog = load_exercise_catalog()

    filtered = []
    for ex in catalog:
        if phase and ex["phase"] != phase:
            continue
        if environment not in ex["environments"]:
            continue
        if ex["equipment"] not in allowed_eq:
            continue
        # Hostel workouts avoid loud jumping drills unless explicitly at home/campus/gym
        if environment == "hostel" and not ex.get("quiet_hostel", True):
            continue
        filtered.append(ex)
    return filtered
