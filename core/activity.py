"""세션에만 남는 학습 기록 인터페이스."""

from datetime import datetime
from typing import Any
import streamlit as st


def record_activity(
    *,
    room: str,
    mode: str,
    problem_id: str | None,
    submitted_answer: Any,
    is_correct: bool,
    attempt_no: int = 1,
    hints_used: int = 0,
    duration_sec: int = 0,
    misconception_tags: list[str] | None = None,
) -> dict[str, Any]:
    """학습 기록을 session_state에 쌓고, 나중의 DB 저장과 바꿀 수 있는 한 곳입니다."""
    record = {
        "시각": datetime.now().isoformat(timespec="seconds"),
        "방": room,
        "모드": mode,
        "문제 ID": problem_id,
        "제출 답": submitted_answer,
        "정오": bool(is_correct),
        "시도 횟수": int(attempt_no),
        "힌트 단계": int(hints_used),
        "걸린 시간": int(duration_sec),
        "오개념 코드": misconception_tags or [],
    }
    if "activity_records" not in st.session_state:
        st.session_state.activity_records = []
    st.session_state.activity_records.append(record)
    return record
