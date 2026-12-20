from pathlib import Path

from pathlib import Path

import streamlit as st

from core.activity import record_activity
from core.share_code import encode_share_code, decode_share_code
from core.models import validate_creation


def test_activity_record_is_added_to_session(monkeypatch):
    st.session_state.clear()
    record_activity(
        room="fraction_workshop", mode="solve", problem_id="fw-001",
        submitted_answer={"numerator": 3, "denominator": 4},
        is_correct=True,
    )
    assert len(st.session_state.activity_records) == 1


def test_share_code_round_trip():
    data = {
        "schema_version": 1, "room": "fraction_workshop", "title": "피자",
        "payload": {"whole": {"shape": "circle", "parts": 4}, "filled": [0, 1, 2]},
    }
    code = encode_share_code(data)
    assert decode_share_code(code) == data


def test_bad_share_code_is_rejected():
    try:
        decode_share_code("잘못된코드")
        assert False
    except ValueError as error:
        assert "읽을 수 없" in str(error)


def test_app_has_no_secrets_or_database_references():
    app_text = Path("app.py").read_text(encoding="utf-8")
    assert "st.secrets" not in app_text
    assert "db.client" not in app_text


def test_share_code_rejects_fraction_workshop_out_of_range():
    data = {
        "schema_version": 1, "room": "fraction_workshop", "title": "범위 밖",
        "payload": {"whole": {"shape": "circle", "parts": 11}, "filled": [0]},
    }
    valid, _ = validate_creation(data)
    assert not valid


def test_share_code_rejects_unit_shop_out_of_range():
    data = {
        "schema_version": 1, "room": "unit_fraction_shop", "title": "범위 밖",
        "payload": {"n": 8, "k": 9},
    }
    valid, _ = validate_creation(data)
    assert not valid
