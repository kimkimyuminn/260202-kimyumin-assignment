"""모든 방이 열린 방 지도."""

import streamlit as st

from rooms.registry import ROOM_CLASSES


def render_map() -> None:
    nickname = st.session_state.get("nickname", "별명 없음")
    st.title(f"🧭 {nickname}의 방 지도")
    st.write("가고 싶은 방을 골라 보세요.")
    cards = st.columns(2)
    for index, room_cls in enumerate(ROOM_CLASSES):
        room = room_cls()
        with cards[index % 2]:
            st.markdown(f"### {room.meta['theme']} {room.meta['name']}")
            st.caption(room.meta["summary"])
            if st.button("방에 들어가기", key=f"enter_{room.meta['id']}",
                         use_container_width=True):
                st.session_state.active_room = room.meta["id"]
                st.session_state.page = "room"
                st.rerun()
