"""분수 그림과 정확한 크기 계산에 쓰는 도구입니다."""

from fractions import Fraction


def compare_fractions(a_num: int, a_den: int, b_num: int, b_den: int) -> int:
    """두 분수를 정확히 비교합니다. 같으면 0, 앞이 크면 1입니다."""
    first = Fraction(a_num, a_den)
    second = Fraction(b_num, b_den)
    return (first > second) - (first < second)
