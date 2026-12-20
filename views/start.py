"""설정이나 로그인 없이 시작하는 첫 화면."""

import streamlit as st

AVATARS = {
    "곰": ("🐻", "assets/avatar_bear.svg"),
    "토끼": ("🐰", "assets/avatar_rabbit.svg"),
    "고양이": ("🐱", "assets/avatar_cat.svg"),
    "개구리": ("🐸", "assets/avatar_frog.svg"),
    "여우": ("🦊", "assets/avatar_fox.svg"),
    "판다": ("🐼", "assets/avatar_panda.svg"),
}


def render_start() -> None:
    st.title("분수 탐구실")
    st.info("창을 닫으면 기록이 사라져요. 수업이 끝나면 기록 파일을 저장해요")
    st.markdown("## 🐻 몽글이가 반겨요!")
    st.write("분수를 그림으로 살펴보고, 내 작품을 친구와 공유해 봐요.")
    st.caption("이름 대신 별명을 써요. 실명이나 개인정보는 입력하지 마세요.")
    nickname = st.text_input("별명 (선택)", max_chars=12)
    choice = st.radio("아바타 (선택)", list(AVATARS), horizontal=True)
    emoji, image_path = AVATARS[choice]
    st.image(image_path, width=92)
    if st.button("시작하기", use_container_width=True):
        st.session_state.nickname = nickname.strip() or "별명 없음"
        st.session_state.avatar = emoji
        st.session_state.page = "map"
        st.rerun()
