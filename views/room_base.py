"""각 방의 공통 머리말, 모드, 이동 버튼을 그립니다."""

import streamlit as st


def render_room(room, repo=None) -> None:
    meta = room.meta
    st.button("← 방 지도로", key="room_map", on_click=_go_to_map)
    st.title(f"{meta['theme']} {meta['name']}")
    st.image(meta.get("mascot_image", "assets/mascot_smile.svg"), width=92)
    mode = st.radio("무엇을 해 볼까?", ["탐구", "만들기", "풀기"],
                    horizontal=True, key=f"mode_{meta['id']}")
    mascot_lines = {
        "탐구": "조각을 눌러서 색칠해 봐요. 숫자가 어떻게 바뀌는지 잘 보세요!",
        "만들기": "손님이 먹을 주문서나 레시피를 만들어 볼까요?",
        "풀기": "주문이 들어왔어요! 그림을 보고 분수로 써 주세요.",
    }
    if meta["id"] == "unit_fraction_shop":
        mascot_lines = {
            "탐구": "조각을 하나씩 올려 보세요. 숫자가 어떻게 달라지죠?",
            "만들기": "나만의 케이크 레시피를 만들어 보세요!",
            "풀기": "주문이에요! 조각이 몇 개 필요할까요?",
        }
    st.markdown(
        f'<div class="speech"><b>{meta["mascot"]} 몽글이</b><br>'
        f'{meta["purpose"]}<br>오늘의 목표: {meta["goal"]}<br>'
        f'<b>{mascot_lines[mode]}</b></div>',
        unsafe_allow_html=True,
    )
    st.divider()
    if meta["id"] in {"sample_room", "fraction_workshop", "unit_fraction_shop"}:
        renderer = {"탐구": room.render_explore, "만들기": room.render_create,
                    "풀기": room.render_solve}[mode]
        renderer(repo)
    else:
        st.info("이 방은 준비 중이에요. 조금만 기다려 주세요!")
        st.markdown(f"{meta['mascot']} “{meta['purpose']} {meta['goal']}”")
    left, right = st.columns(2)
    with left:
        if st.button("💡 힌트", use_container_width=True, key=f"hint_{meta['id']}"):
            count = st.session_state.get(f"hints_{meta['id']}", 0) + 1
            st.session_state[f"hints_{meta['id']}"] = min(count, 3)
            st.info(["그림을 천천히 살펴봐요.", "전체 조각 수와 칠한 조각 수를 따로 세어 봐요.",
                     "조각 수를 손가락으로 하나씩 짚어 봐요."][min(count, 3) - 1])
    with right:
        if st.button("탐구로 돌아가기", use_container_width=True, key=f"explore_{meta['id']}"):
            st.session_state[f"mode_{meta['id']}"] = "탐구"
            st.rerun()


def _go_to_map() -> None:
    st.session_state.page = "map"
