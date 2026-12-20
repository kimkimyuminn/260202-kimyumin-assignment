"""분수 탐구실 앱의 진입점과 간단한 화면 이동을 맡습니다."""

import streamlit as st

from db.client import get_repository, is_memory_mode
from views.login import render_login
from views.map import render_map
from views.room_base import render_room
from views.teacher import render_teacher
from rooms.registry import get_room
from assets.style import apply_style

st.set_page_config(page_title="분수 탐구실", page_icon="🧪", layout="wide")
apply_style()

repo = get_repository()
if is_memory_mode():
    st.warning("임시 저장 모드: 새로고침하면 기록이 사라져요")

if "page" not in st.session_state:
    st.session_state.page = "login"

with st.sidebar:
    st.markdown("## 🧪 분수 탐구실")
    if st.session_state.get("student"):
        student = st.session_state.student
        st.caption(f"{student['avatar']} {student['nickname']} 친구")
        if st.button("방 지도로", use_container_width=True):
            st.session_state.page = "map"
            st.rerun()
        if st.button("로그아웃", use_container_width=True):
            st.session_state.pop("student", None)
            st.session_state.pop("active_room", None)
            st.session_state.page = "login"
            st.rerun()
    if not st.session_state.get("student"):
        st.divider()
        st.caption("관리자")
        if st.button("교사 도구", use_container_width=False):
            st.session_state.page = "teacher"
            st.rerun()

page = st.session_state.page
if page == "login":
    render_login(repo)
elif page == "map":
    if not st.session_state.get("student"):
        st.session_state.page = "login"
        st.rerun()
    render_map(repo)
elif page == "room":
    room_id = st.session_state.get("active_room")
    room = get_room(room_id) if room_id else None
    if not st.session_state.get("student"):
        st.session_state.page = "login"
        st.rerun()
    elif room:
        render_room(room, repo)
    else:
        st.session_state.page = "map"
        st.rerun()
elif page == "teacher":
    render_teacher(repo)
else:
    st.session_state.page = "login"
    st.rerun()
