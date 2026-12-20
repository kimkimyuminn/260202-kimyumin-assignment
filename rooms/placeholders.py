"""요청한 7개 방의 준비 중 화면에 쓸 정보입니다."""

import streamlit as st

from rooms.base import Room

ROOM_INFO = [
    ("sharing_workshop", "나눔 작업실", "🧁", "똑같이 나누기를 살펴봐요.", "같은 크기로 나눠 봐요."),
    ("fraction_workshop", "분수 공방", "🍕", "전체와 부분을 살펴봐요.", "진분수를 읽고 써 봐요."),
    ("unit_fraction_shop", "단위분수 가게", "🛍️", "단위분수를 살펴봐요.", "1/n이 무엇인지 알아봐요."),
    ("transform_factory", "변신 공장", "🏭", "분수 모양을 바꿔 봐요.", "가분수와 대분수를 바꿔 봐요."),
    ("numberline_town", "수직선 마을", "🛤️", "수직선에서 분수를 찾아요.", "분수가 있는 곳을 찾아봐요."),
    ("compare_arena", "크기 비교 경기장", "🏟️", "분수의 크기를 살펴봐요.", "두 분수를 비교해 봐요."),
    ("detective_squad", "분수 탐정단", "🔎", "이야기 속 분수를 찾아요.", "단서를 모아 문제를 풀어요."),
]


class PlaceholderRoom(Room):
    def __init__(self, room_info):
        room_id, name, theme, purpose, goal = room_info
        self.meta = {
            "id": room_id, "name": name, "theme": theme, "mascot": "🐻",
            "summary": purpose, "purpose": purpose, "goal": goal,
            "theme_color": "#e6ddfa",
            "mascot_image": "assets/mascot_think.svg" if room_id == "numberline_town"
            else "assets/mascot_smile.svg",
        }

    def render_explore(self, repo):
        st.info("이 방은 준비 중이에요!")

    def render_create(self, repo):
        self.render_explore(repo)

    def render_solve(self, repo):
        self.render_explore(repo)


def _room_type(room_info):
    class NamedPlaceholder(PlaceholderRoom):
        def __init__(self):
            super().__init__(room_info)
    NamedPlaceholder.__name__ = "".join(word.title() for word in room_info[1].split())
    return NamedPlaceholder


(SharingWorkshop, FractionWorkshop, UnitFractionShop, TransformFactory,
 NumberlineTown, CompareArena, DetectiveSquad) = map(_room_type, ROOM_INFO)
