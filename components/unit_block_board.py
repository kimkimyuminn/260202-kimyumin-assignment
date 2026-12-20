"""단위분수 가게의 양방향 블록 컴포넌트."""

from pathlib import Path

import streamlit.components.v1 as components

_component = components.declare_component(
    "unit_block_board",
    path=str(Path(__file__).parent / "unit_block_board_frontend"),
)


def unit_block_board(n: int, placed: int, key: str, stage: int = 1) -> dict:
    return _component(
        n=n, placed=placed, stage=stage, key=key,
        default={"n": n, "placed": placed},
    )
