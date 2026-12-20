"""학생이 들어갈 수 있는 방을 보여 주는 지도."""

import streamlit as st

from rooms.registry import ROOM_CLASSES


def render_map(repo) -> None:
    student = st.session_state.student
    try:
        classroom = repo.get_class(student["class_code"])
    except Exception:
        st.error("방 목록을 가져오지 못했어요. 잠시 뒤 다시 들어와 주세요.")
        return
    open_rooms = set(classroom.get("open_rooms", [])) if classroom else set()
    st.title(f"{student['avatar']} {student['nickname']}의 방 지도")
    st.write("가고 싶은 방을 골라 보세요. 잠긴 방은 선생님이 열어 주실 거예요.")
    cards = st.columns(2)
    for index, room_cls in enumerate(ROOM_CLASSES):
        room = room_cls()
        with cards[index % 2]:
            is_sample = room.meta["id"] == "sample_room"
            implemented = room.meta["id"] in {"sample_room", "fraction_workshop", "unit_fraction_shop"}
            opened = is_sample or (implemented and room.meta["id"] in open_rooms)
            lock = "" if opened else " 🔒"
            st.markdown(f"### {room.meta['theme']} {room.meta['name']}{lock}")
            st.caption(room.meta["summary"])
            if opened:
                if st.button("방에 들어가기", key=f"enter_{room.meta['id']}",
                             use_container_width=True):
                    st.session_state.active_room = room.meta["id"]
                    st.session_state.page = "room"
                    st.rerun()
            else:
                st.button("준비 중", key=f"locked_{room.meta['id']}", disabled=True,
                          use_container_width=True)
