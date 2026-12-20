"""학생 정보와 작품 자료를 확인하는 작은 도구들입니다."""

import re
import json
from typing import Any

ROOM_IDS = {
    "sharing_workshop",
    "fraction_workshop",
    "unit_fraction_shop",
    "transform_factory",
    "numberline_town",
    "compare_arena",
    "detective_squad",
    "sample_room",
}


def validate_creation(data: Any, student_id: str, class_code: str) -> tuple[bool, str]:
    """공통 작품 틀과 기본 자료형을 검사합니다."""
    if not isinstance(data, dict):
        return False, "작품 자료를 읽을 수 없어요."
    if type(data.get("schema_version")) is not int or data.get("schema_version") != 1:
        return False, "작품 버전이 맞지 않아요."
    room_id = data.get("room")
    if room_id not in ROOM_IDS:
        return False, "등록되지 않은 방의 작품이에요."
    title = data.get("title")
    payload = data.get("payload")
    if not isinstance(title, str) or not title.strip() or len(title) > 80:
        return False, "작품 이름을 1~80자로 적어 주세요."
    if not isinstance(payload, dict):
        return False, "작품 안의 자료가 너무 크거나 바르지 않아요."
    try:
        if len(json.dumps(payload, ensure_ascii=False, allow_nan=False)) > 20_000:
            return False, "작품 안의 자료가 너무 커요."
    except (TypeError, ValueError):
        return False, "작품 안에 저장할 수 없는 자료가 있어요."
    if room_id == "sample_room":
        whole = payload.get("whole")
        filled = payload.get("filled")
        if not isinstance(whole, dict) or whole.get("shape") != "circle":
            return False, "원 모양 작품 자료를 확인해 주세요."
        parts = whole.get("parts")
        if type(parts) is not int or not 2 <= parts <= 12:
            return False, "조각 수는 2부터 12까지예요."
        if (not isinstance(filled, list)
                or any(type(piece) is not int or piece < 0 or piece >= parts for piece in filled)
                or len(set(filled)) != len(filled)):
            return False, "칠한 조각을 다시 확인해 주세요."
    elif room_id == "fraction_workshop":
        whole = payload.get("whole")
        filled = payload.get("filled")
        if not isinstance(whole, dict) or whole.get("shape") not in {"circle", "rectangle", "star", "hexagon"}:
            return False, "지원하는 모양을 골라 주세요."
        parts = whole.get("parts")
        if type(parts) is not int or not 2 <= parts <= 10:
            return False, "조각 수는 2부터 10까지예요."
        if not isinstance(filled, list) or not 1 <= len(filled) <= parts:
            return False, "1개 이상 전체 조각 수 이하로 칠해 주세요."
        if (any(type(piece) is not int or piece < 0 or piece >= parts for piece in filled)
                or len(set(filled)) != len(filled)):
            return False, "칠한 조각을 다시 확인해 주세요."
    elif room_id == "unit_fraction_shop":
        n = payload.get("n")
        k = payload.get("k")
        if type(n) is not int or not 2 <= n <= 10:
            return False, "n은 2부터 10까지예요."
        if type(k) is not int or not 1 <= k <= n:
            return False, "올릴 조각 수는 1개 이상 전체 조각 수 이하예요."
    if data.get("author_student_id") != student_id or data.get("class_code") != class_code:
        return False, "작품을 만든 친구 정보가 맞지 않아요."
    return True, "저장할 수 있어요."


def valid_class_code(code: str) -> bool:
    return bool(re.fullmatch(r"[A-Z0-9]{6}", code))


def valid_nickname(nickname: str) -> bool:
    return 1 <= len(nickname.strip()) <= 12
