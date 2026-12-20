import re
from pathlib import Path

import pytest

from core.curriculum import is_allowed_problem
from rooms.fraction_workshop.problems import generate_problem as generate_fraction
from rooms.fraction_workshop.problems import grade_fraction
from rooms.unit_fraction_shop.problems import generate_problem as generate_unit
from rooms.unit_fraction_shop.problems import grade_unit


@pytest.mark.parametrize("kind,answer,correct,tags", [
    ("read_picture", {"numerator": 3, "denominator": 4}, True, []),
    ("read_picture", {"numerator": 4, "denominator": 3}, False, ["SWAP_NUM_DEN"]),
    ("read_picture", {"numerator": 1, "denominator": 4}, False, ["COUNT_UNSHADED_AS_DENOM"]),
    ("color_it", {"filled": [0, 1, 2]}, True, []),
    ("color_it", {"filled": [0, 0, 2]}, False, []),
    ("read_aloud", {"choice": "4분의 3"}, True, []),
    ("read_aloud", {"choice": "3분의 4"}, False, []),
    ("equal_check", {"can_fraction": False}, True, []),
])
def test_fraction_grading_cases(kind, answer, correct, tags):
    problem = {"id": "fw-test", "type": kind, "parts": 4, "filled": 3,
               "shape": "circle", "fractions": [{"numerator": 3, "denominator": 4}]}
    result, result_tags = grade_fraction(problem, answer)
    assert result is correct
    assert result_tags == tags


def test_fraction_equal_parts_misconception():
    problem = {"type": "equal_check", "parts": 4, "filled": 2,
               "fractions": [{"numerator": 2, "denominator": 4}]}
    correct, tags = grade_fraction(problem, {"can_fraction": True})
    assert not correct
    assert "UNEQUAL_PARTS_OK" in tags


@pytest.mark.parametrize("kind,answer,correct,tags", [
    ("count_to_fraction", {"numerator": 4, "denominator": 6}, True, []),
    ("count_to_fraction", {"numerator": 6, "denominator": 4}, False, ["NUM_AS_PARTS"]),
    ("fraction_to_count", {"count": 4}, True, []),
    ("fraction_to_count", {"count": 6}, False, []),
    ("how_many_for_whole", {"count": 6}, True, []),
    ("build_it", {"placed": 4}, True, []),
    ("build_it", {"placed": 2}, False, []),
    ("unit_or_not", {"chosen": ["1/6"]}, True, []),
])
def test_unit_grading_cases(kind, answer, correct, tags):
    problem = {"id": "ufs-test", "type": kind, "n": 6, "k": 4,
               "fractions": [{"numerator": 4, "denominator": 6}]}
    result, result_tags = grade_unit(problem, answer)
    assert result is correct
    assert result_tags == tags


def test_unit_unit_fraction_misread_tag():
    problem = {"type": "unit_or_not", "n": 5, "k": 2,
               "fractions": [{"numerator": 2, "denominator": 5}]}
    correct, tags = grade_unit(problem, {"chosen": ["2/5"], "wrong_unit_fraction": True})
    assert not correct
    assert "UNIT_FRACTION_MISREAD" in tags


@pytest.mark.parametrize("numerator,denominator,tag", [
    (1, 4, "COUNT_UNSHADED_AS_DENOM"),
    (3, 1, "COUNT_UNSHADED_AS_DENOM"),
    (1, 3, "COUNT_UNSHADED_AS_DENOM"),
])
def test_fraction_unshaded_misconception_cases(numerator, denominator, tag):
    problem = {"type": "read_picture", "parts": 4, "filled": 3,
               "fractions": [{"numerator": 3, "denominator": 4}]}
    correct, tags = grade_fraction(problem, {"numerator": numerator, "denominator": denominator})
    assert not correct
    assert tag in tags


@pytest.mark.parametrize("kind,answer,expected", [
    ("read_picture", {"numerator": 2, "denominator": 4}, True),
    ("read_picture", {"numerator": 0, "denominator": 4}, False),
    ("color_it", {"filled": [0, 1]}, True),
    ("same_whole_diff_shape", {"filled": [0, 3]}, True),
    ("read_aloud", {"choice": "4분의 1"}, False),
    ("friend_order", {"numerator": 2, "denominator": 4}, True),
])
def test_fraction_more_correct_or_wrong_cases(kind, answer, expected):
    problem = {"type": kind, "parts": 4, "filled": 2,
               "shape": "circle", "fractions": [{"numerator": 2, "denominator": 4}]}
    correct, _ = grade_fraction(problem, answer)
    assert correct is expected


@pytest.mark.parametrize("answer,expected", [
    ({"numerator": 4, "denominator": 6}, True),
    ({"numerator": 6, "denominator": 4}, False),
    ({"numerator": 2, "denominator": 6}, False),
])
def test_unit_count_to_fraction_more_cases(answer, expected):
    problem = {"type": "count_to_fraction", "n": 6, "k": 4,
               "fractions": [{"numerator": 4, "denominator": 6}]}
    correct, _ = grade_unit(problem, answer)
    assert correct is expected


def test_fraction_generated_200_allowed():
    for index in range(200):
        problem = generate_fraction(["easy", "medium", "hard"][index % 3], seed=index)
        allowed, reason = is_allowed_problem(problem)
        assert allowed, reason


def test_unit_generated_200_allowed():
    for index in range(200):
        problem = generate_unit(["easy", "medium", "hard"][index % 3], seed=index)
        allowed, reason = is_allowed_problem(problem)
        assert allowed, reason


def test_no_fraction_addition_operator_text_in_room_sources():
    roots = [
        Path("rooms/fraction_workshop/__init__.py"),
        Path("rooms/unit_fraction_shop/__init__.py"),
        Path("components/fraction_board_frontend/index.html"),
        Path("components/unit_block_board_frontend/index.html"),
    ]
    pattern = re.compile(r"[0-9]/[0-9]\s*\+\s*[0-9]/[0-9]")
    for root in roots:
        text = root.read_text(encoding="utf-8")
        assert not pattern.search(text)
