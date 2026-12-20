"""분수 탐구실 앱의 바로 시작하는 진입점."""

import streamlit as st

from views.start import render_start
from views.map import render_map
from views.room_base import render_room
from views.records import render_records
from rooms.registry import get_room
from assets.style import apply_style

st.set_page_config(page_title="분수 탐구실", page_icon="🧪", layout="wide")
apply_style()

if "activity_records" not in st.session_state:
    st.session_state.activity_records = []
if "page" not in st.session_state:
    st.session_state.page = "start"

st.caption("창을 닫으면 기록이 사라져요. 수업이 끝나면 기록 파일을 저장해요")
with st.sidebar:
    st.markdown("## 🧪 분수 탐구실")
    nickname = st.session_state.get("nickname")
    avatar = st.session_state.get("avatar")
    if nickname:
        st.caption(f"{avatar or '🧪'} {nickname}")
    if st.button("방 지도로", use_container_width=True):
        st.session_state.page = "map"
        st.rerun()
    if st.button("내 기록", use_container_width=True):
        st.session_state.page = "records"
        st.rerun()
    if st.button("처음 화면으로", use_container_width=True):
        st.session_state.page = "start"
        st.rerun()

page = st.session_state.page
if page == "start":
    render_start()
elif page == "map":
    render_map()
elif page == "room":
    room_id = st.session_state.get("active_room")
    room = get_room(room_id) if room_id else None
    if room:
        render_room(room)
    else:
        st.session_state.page = "map"
        st.rerun()
elif page == "records":
    render_records()
else:
    st.session_state.page = "start"
    st.rerun()
