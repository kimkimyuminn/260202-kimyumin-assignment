"""분수 공방의 양방향 그림과 수직선 컴포넌트."""

from pathlib import Path

import streamlit.components.v1 as components

_component = components.declare_component(
    "fraction_board",
    path=str(Path(__file__).parent / "fraction_board_frontend"),
)


def fraction_board(shape: str, parts: int, filled: list[int], key: str, stage: int = 1) -> dict:
    return _component(
        shape=shape,
        parts=parts,
        filled=filled,
        key=key,
        stage=stage,
        default={"shape": shape, "parts": parts, "filled": filled},
    )
