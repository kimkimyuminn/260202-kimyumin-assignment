import pytest

from core.curriculum import is_allowed_problem


def problem(kind, *fractions):
    return {"type": kind, "fractions": [
        {"numerator": numerator, "denominator": denominator}
        for numerator, denominator in fractions
    ]}


@pytest.mark.parametrize("item", [
    problem("identify", (1, 2)), problem("identify", (3, 5)),
    problem("represent", (2, 7)), problem("count", (4, 9)),
    problem("group", (8, 10)), problem("convert", (5, 3)),
    problem("compare", (1, 3), (1, 5)), problem("compare", (2, 7), (6, 7)),
    problem("compare", (3, 4), (1, 4)),
    problem("identify", (9, 10)), problem("represent", (1, 10)),
    problem("convert", (7, 4)),
])
def test_allowed_problems(item):
    allowed, reason = is_allowed_problem(item)
    assert allowed, reason


@pytest.mark.parametrize("item", [
    problem("add", (1, 4), (1, 4)), problem("subtract", (3, 4), (1, 4)),
    problem("multiply", (1, 2), (1, 3)), problem("divide", (1, 2), (1, 3)),
    problem("reduce", (2, 4)), problem("common_denominator", (1, 2), (1, 3)),
    problem("compare", (2, 3), (3, 4)), problem("compare", (1, 3), (2, 5)),
    problem("compare", (2, 3)), problem("identify", (4, 4)),
    problem("represent", (5, 3)), problem("identify", (1, 13)),
    problem("identify", (11, 12)), problem("identify", (1, 12)),
    {"type": "count", "fractions": [{"numerator": 1, "denominator": 1.5}]},
    {"type": "unknown", "fractions": []},
])
def test_forbidden_problems(item):
    allowed, _ = is_allowed_problem(item)
    assert not allowed
