"""분수 공방 문제 생성과 채점."""

import json
import random
from pathlib import Path
from typing import Any

from core.curriculum import is_allowed_problem

DATA_FILE = Path(__file__).parents[2] / "data" / "problems" / "fraction_workshop.json"


def load_fixed_problems() -> list[dict[str, Any]]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return data if isinstance(data, list) else []


def generate_problem(difficulty: str = "easy", seed: int | None = None) -> dict[str, Any]:
    rng = random.Random(seed)
    limits = {"easy": 4, "medium": 8, "hard": 10}
    maximum = limits.get(difficulty, 4)
    types_easy = ["read_picture", "color_it", "read_aloud"]
    types_hard = types_easy + ["same_whole_diff_shape", "equal_check", "friend_order"]
    problem_type = rng.choice(types_hard if difficulty == "hard" else types_easy)
    parts = rng.randint(2, maximum)
    filled = rng.randint(1, parts)
    problem = {
        "id": f"generated-{rng.randrange(1_000_000):06d}",
        "type": problem_type,
        "difficulty": difficulty,
        "parts": parts,
        "filled": filled,
        "shape": rng.choice(["circle", "rectangle", "star", "hexagon"]),
        "fractions": [{"numerator": filled, "denominator": parts}],
    }
    allowed, reason = is_allowed_problem(problem)
    if not allowed:
        raise ValueError(reason)
    return problem


def grade_fraction(problem: dict[str, Any], answer: dict[str, Any]) -> tuple[bool, list[str]]:
    parts = int(problem["parts"])
    filled = int(problem["filled"])
    kind = problem["type"]
    tags: list[str] = []

    if kind == "read_picture":
        numerator = answer.get("numerator")
        denominator = answer.get("denominator")
        correct = numerator == filled and denominator == parts
        if not correct:
            if numerator == parts - filled and denominator == parts:
                tags.append("COUNT_UNSHADED_AS_DENOM")
            elif numerator == filled and denominator == parts - filled:
                tags.append("COUNT_UNSHADED_AS_DENOM")
            elif numerator == parts - filled and denominator == filled:
                tags.append("COUNT_UNSHADED_AS_DENOM")
            elif numerator == parts and denominator == filled:
                tags.append("SWAP_NUM_DEN")
    elif kind == "color_it":
        pieces = answer.get("filled", [])
        correct = isinstance(pieces, list) and len(set(pieces)) == filled and all(
            type(piece) is int and 0 <= piece < parts for piece in pieces
        )
    elif kind == "read_aloud":
        correct = answer.get("choice") == f"{parts}분의 {filled}"
    elif kind == "same_whole_diff_shape":
        pieces = answer.get("filled", [])
        correct = isinstance(pieces, list) and len(set(pieces)) == filled and all(
            type(piece) is int and 0 <= piece < parts for piece in pieces
        )
    elif kind == "equal_check":
        correct = answer.get("can_fraction") is False
        if answer.get("can_fraction") is True:
            tags.append("UNEQUAL_PARTS_OK")
    elif kind == "friend_order":
        numerator = answer.get("numerator")
        denominator = answer.get("denominator")
        correct = numerator == filled and denominator == parts
        if not correct:
            if numerator == parts and denominator == filled:
                tags.append("SWAP_NUM_DEN")
    else:
        correct = False
    return correct, tags
