"""오개념 이름과 이어서 해볼 탐구 활동을 모아 둡니다."""

MISCONCEPTIONS = {
    "COUNT_UNSHADED_AS_DENOM": {
        "description": "칠하지 않은 조각 수로 분수의 수를 잘못 셈",
        "activity": "같은 크기의 조각을 하나씩 칠하고, 전체 조각과 칠한 조각을 따로 세어 봐요.",
    },
    "BIGGER_DENOM_BIGGER": {
        "description": "분모가 클수록 분수도 크다고 생각함",
        "activity": "같은 크기의 도형을 더 많은 조각으로 나누어 한 조각 크기를 살펴봐요.",
    },
    "UNEQUAL_PARTS_OK": {
        "description": "크기가 다른 조각도 똑같이 나눈 것으로 생각함",
        "activity": "도형을 똑같은 크기로 나눈 그림과 그렇지 않은 그림을 비교해 봐요.",
    },
    "NUMBERLINE_COUNT_MARKS": {
        "description": "수직선의 칸 수 대신 눈금 수를 셈",
        "activity": "0과 1 사이에 생긴 칸을 세어 분모를 찾아봐요.",
    },
}


def misconception_record(tags: list[str] | None) -> list[str]:
    """등록된 태그만 기록할 수 있도록 걸러냅니다."""
    return [tag for tag in (tags or []) if tag in MISCONCEPTIONS]
