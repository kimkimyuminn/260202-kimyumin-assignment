"""3학년 분수 범위에서 다룰 수 있는 문제인지 확인합니다."""

from fractions import Fraction
from typing import Any

MIN_DENOMINATOR = 2
MAX_DENOMINATOR = 10


def fraction_value(value: dict[str, Any]) -> Fraction:
    """분수 자료를 정확한 값으로 바꿉니다."""
    numerator = value.get("numerator")
    denominator = value.get("denominator")
    if not isinstance(numerator, int) or isinstance(numerator, bool):
        raise ValueError("분자는 정수여야 해요.")
    if not isinstance(denominator, int) or isinstance(denominator, bool):
        raise ValueError("분모는 정수여야 해요.")
    if not MIN_DENOMINATOR <= denominator <= MAX_DENOMINATOR:
        raise ValueError("분모는 2부터 10까지 쓸 수 있어요.")
    if numerator < 0:
        raise ValueError("분자는 0보다 작을 수 없어요.")
    return Fraction(numerator, denominator)


def is_allowed_problem(problem: Any) -> tuple[bool, str]:
    """문제 JSON을 검사하고, 허용 여부와 쉬운 까닭을 돌려줍니다.

    문제 형식: {"type": "compare", "fractions": [
      {"numerator": 1, "denominator": 3}, ...]}
    """
    if not isinstance(problem, dict):
        return False, "문제 자료가 바르게 만들어지지 않았어요."
    problem_type = problem.get("type")
    if problem_type in {"add", "subtract", "multiply", "divide", "reduce", "common_denominator"}:
        return False, "분수의 계산, 약분, 통분은 아직 다루지 않아요."
    if problem_type not in {
        "identify", "represent", "count", "group", "convert", "compare",
        "read_picture", "color_it", "read_aloud", "same_whole_diff_shape",
        "equal_check", "friend_order", "count_to_fraction",
        "fraction_to_count", "how_many_for_whole", "build_it",
        "unit_or_not", "friend_recipe",
    }:
        return False, "아직 준비되지 않은 문제 형식이에요."

    raw_fractions = problem.get("fractions", [])
    if not isinstance(raw_fractions, list):
        return False, "분수 자료가 바르게 만들어지지 않았어요."
    if not raw_fractions:
        return False, "분수 자료를 하나 이상 넣어 주세요."
    try:
        values = [fraction_value(item) for item in raw_fractions]
    except (ValueError, TypeError, AttributeError) as error:
        return False, str(error)

    if problem_type == "compare":
        if len(values) != 2:
            return False, "크기를 비교할 분수 두 개가 필요해요."
        first, second = raw_fractions
        if first["numerator"] == 1 and second["numerator"] == 1:
            return True, "단위분수끼리 비교해요."
        if first["denominator"] != second["denominator"]:
            return False, "분모가 다른 분수는 단위분수끼리만 비교해요."
        return True, "분모가 같은 분수끼리 비교해요."

    for raw, value in zip(raw_fractions, values):
        numerator = raw["numerator"]
        denominator = raw["denominator"]
        if problem_type in {"identify", "represent"} and not (0 < value < 1):
            return False, "이 활동에서는 1보다 작은 분수를 다뤄요."
        if problem_type == "convert" and numerator < denominator:
            return False, "가분수와 대분수를 바꾸는 문제를 넣어 주세요."
    return True, "배울 수 있는 문제예요."
