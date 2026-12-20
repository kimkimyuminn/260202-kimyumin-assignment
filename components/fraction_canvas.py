"""터치로 조각을 칠하는 로컬 Streamlit 컴포넌트."""

from pathlib import Path

import streamlit.components.v1 as components

_component = components.declare_component(
    "fraction_canvas", path=str(Path(__file__).parent / "frontend")
)


def fraction_canvas(parts: int, filled: list[int], key: str) -> dict:
    return _component(parts=parts, filled=filled, key=key, default={"filled": filled})
