"""각 방의 공통 머리말, 모드, 이동 버튼을 그립니다."""

import streamlit as st


def render_room(room, repo=None) -> None:
    meta = room.meta
    st.button("← 방 지도로", key="room_map", on_click=_go_to_map)
    st.title(f"{meta['theme']} {meta['name']}")
    st.image(meta.get("mascot_image", "assets/mascot_smile.svg"), width=92)
    if meta["id"] == "fraction_workshop":
        st.markdown(
            '<svg width="520" height="90" viewBox="0 0 520 90" role="img" aria-label="피자 공방">'
            '<rect x="0" y="0" width="520" height="90" rx="18" fill="#fff4df"/>'
            '<circle cx="80" cy="45" r="38" fill="#c94b35" stroke="#7c3f2a" stroke-width="4"/>'
            '<circle cx="80" cy="45" r="29" fill="#ffd166" stroke="#fff" stroke-width="2"/>'
            '<circle cx="260" cy="45" r="30" fill="#fff" stroke="#7c3f2a" stroke-width="4"/>'
            '<rect x="230" y="15" width="60" height="60" rx="8" fill="#8b4513" stroke="#7c3f2a" stroke-width="3"/>'
            '<rect x="420" y="18" width="70" height="55" rx="12" fill="#fff" stroke="#e8a1b3" stroke-width="4"/>'
            '</svg>',
            unsafe_allow_html=True,
        )
    elif meta["id"] == "unit_fraction_shop":
        st.markdown(
            '<svg width="520" height="90" viewBox="0 0 520 90" role="img" aria-label="케이크 가게">'
            '<rect x="0" y="0" width="520" height="90" rx="18" fill="#fff5f7"/>'
            '<rect x="35" y="20" width="180" height="50" rx="12" fill="#f7b2bd" stroke="#b66f82" stroke-width="4"/>'
            '<circle cx="300" cy="45" r="34" fill="#fff" stroke="#b66f82" stroke-width="4"/>'
            '<circle cx="300" cy="45" r="22" fill="#ffd9e2"/>'
            '<rect x="390" y="18" width="82" height="55" rx="10" fill="#fff" stroke="#d98aa8" stroke-width="4"/>'
            '</svg>',
            unsafe_allow_html=True,
        )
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
