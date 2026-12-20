"""단위분수 가게 문제 생성과 채점."""

import json
import random
from pathlib import Path
from typing import Any

from core.curriculum import is_allowed_problem

DATA_FILE = Path(__file__).parents[2] / "data" / "problems" / "unit_fraction_shop.json"


def load_fixed_problems() -> list[dict[str, Any]]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return data if isinstance(data, list) else []


def generate_problem(difficulty: str = "easy", seed: int | None = None) -> dict[str, Any]:
    rng = random.Random(seed)
    maximum = {"easy": 5, "medium": 8, "hard": 10}.get(difficulty, 5)
    types_easy = ["count_to_fraction", "fraction_to_count", "how_many_for_whole"]
    types_hard = types_easy + ["build_it", "unit_or_not", "friend_recipe"]
    kind = rng.choice(types_hard if difficulty == "hard" else types_easy)
    n = rng.randint(2, maximum)
    k = rng.randint(1, n)
    problem = {
        "id": f"generated-{rng.randrange(1_000_000):06d}",
        "type": kind,
        "difficulty": difficulty,
        "n": n,
        "k": k,
        "fractions": [{"numerator": k, "denominator": n}],
    }
    allowed, reason = is_allowed_problem(problem)
    if not allowed:
        raise ValueError(reason)
    return problem


def grade_unit(problem: dict[str, Any], answer: dict[str, Any]) -> tuple[bool, list[str]]:
    n = int(problem["n"])
    k = int(problem["k"])
    kind = problem["type"]
    tags: list[str] = []

    if kind == "count_to_fraction":
        correct = answer.get("numerator") == k and answer.get("denominator") == n
        if answer.get("numerator") == n and answer.get("denominator") == k:
            tags.append("NUM_AS_PARTS")
    elif kind == "fraction_to_count":
        correct = answer.get("count") == k
        if not correct and answer.get("count") == n + 1:
            tags.append("NUMBERLINE_COUNT_MARKS")
    elif kind == "how_many_for_whole":
        correct = answer.get("count") == n
    elif kind == "build_it":
        correct = answer.get("placed") == k
    elif kind == "unit_or_not":
        chosen = answer.get("chosen", [])
        correct = chosen == ["1/" + str(n)]
        if answer.get("wrong_unit_fraction"):
            tags.append("UNIT_FRACTION_MISREAD")
    elif kind == "friend_recipe":
        correct = answer.get("numerator") == k and answer.get("denominator") == n
    else:
        correct = False
    return correct, tags
