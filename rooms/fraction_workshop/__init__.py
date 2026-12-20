"""분수 공방의 탐구, 만들기, 풀기 화면."""

import random
import time

import streamlit as st

from components.fraction_board import fraction_board
from core.models import validate_creation
from core.activity import record_activity
from core.share_code import encode_share_code, decode_share_code
from core.curriculum import is_allowed_problem
from rooms.base import Room
from rooms.fraction_workshop.problems import (
    generate_problem,
    grade_fraction,
    load_fixed_problems,
)


class FractionWorkshop(Room):
    meta = {
        "id": "fraction_workshop",
        "name": "분수 공방",
        "theme": "🍕",
        "mascot": "🐻",
        "summary": "전체를 똑같이 나누고 칠한 만큼을 분수로 나타내요.",
        "purpose": "여기는 분수 공방이에요. 피자를 똑같이 나누고, 먹은 만큼을 분수로 써 볼 거예요.",
        "goal": "분모는 전체 조각 수, 분자는 칠한 조각 수예요.",
        "mascot_image": "assets/mascot_smile.svg",
        "theme_color": "#f4a261",
    }

    def _difficulty(self) -> str:
        key = "fraction_workshop_difficulty"
        labels = ["easy", "medium", "hard"]
        names = {"easy": "쉬움", "medium": "보통", "hard": "도전"}
        if key not in st.session_state:
            st.session_state[key] = "easy"
        chosen = st.selectbox(
            "난이도",
            labels,
            index=labels.index(st.session_state[key]),
            format_func=lambda value: names[value],
            key="fraction_workshop_difficulty_select",
        )
        st.session_state[key] = chosen
        return chosen

    def _adjust_difficulty(self, correct: bool) -> None:
        key = "fraction_workshop_difficulty"
        streak_key = "fraction_workshop_streak"
        streak = st.session_state.get(streak_key, 0)
        streak = streak + 1 if correct else -1
        if correct and streak >= 3:
            levels = ["easy", "medium", "hard"]
            index = levels.index(st.session_state[key])
            st.session_state[key] = levels[min(2, index + 1)]
            streak = 0
        elif not correct and streak <= -2:
            levels = ["easy", "medium", "hard"]
            index = levels.index(st.session_state[key])
            st.session_state[key] = levels[max(0, index - 1)]
        st.session_state[streak_key] = streak

    def _stage(self) -> int:
        key = "fraction_workshop_stage"
        if key not in st.session_state:
            st.session_state[key] = 1
        if st.button("다음 단계 보기", use_container_width=True):
            st.session_state[key] = min(3, st.session_state[key] + 1)
        return st.session_state[key]

    def render_explore(self, repo=None):
        st.write("조각을 눌러 칠해 보세요. 점수와 정오 판정은 없어요.")
        shape = st.radio("전체 모양", ["circle", "rectangle", "star", "hexagon"],
                         horizontal=True,
                         format_func=lambda value: {"circle": "원", "rectangle": "네모",
                                                    "star": "별", "hexagon": "육각형"}[value],
                         key="fraction_workshop_shape")
        col_minus, col_number, col_plus = st.columns([1, 1, 1])
        if "fraction_workshop_parts" not in st.session_state:
            st.session_state.fraction_workshop_parts = 4
        with col_minus:
            if st.button("조각 -", use_container_width=True):
                st.session_state.fraction_workshop_parts = max(2, st.session_state.fraction_workshop_parts - 1)
        with col_number:
            st.markdown(f"### {st.session_state.fraction_workshop_parts}조각")
        with col_plus:
            if st.button("조각 +", use_container_width=True):
                st.session_state.fraction_workshop_parts = min(10, st.session_state.fraction_workshop_parts + 1)
        parts = st.session_state.fraction_workshop_parts
        if "fraction_workshop_filled" not in st.session_state:
            st.session_state.fraction_workshop_filled = []
        result = fraction_board(
            shape, parts, st.session_state.fraction_workshop_filled,
            key="fraction_workshop_board",
            stage=self._stage(),
        )
        if isinstance(result, dict):
            st.session_state.fraction_workshop_filled = sorted(set(
                piece for piece in result.get("filled", [])
                if type(piece) is int and 0 <= piece < parts
            ))
        st.markdown("**전체**: 나눌 하나의 도형")
        st.markdown("**똑같이 나눈 수**: 전체를 나눈 조각 수 = 분모")
        st.markdown("**칠한 수**: 골라 먹은 조각 수 = 분자")

        if st.session_state.get("fraction_explore_start") is None:
            st.session_state.fraction_explore_start = time.time()
        st.caption("조각 수를 바꿔도 칠한 개수가 유지되는지 살펴볼까요?")
        if st.button("탐구 기록 남기기", use_container_width=True):
            elapsed = int(time.time() - st.session_state.pop("fraction_explore_start", time.time()))
            record_activity(
                room=self.meta["id"], mode="explore", problem_id=None,
                submitted_answer={
                    "shape": shape, "parts": parts,
                    "filled": st.session_state.fraction_workshop_filled,
                },
                is_correct=True, attempt_no=1, hints_used=0,
                duration_sec=elapsed,
            )
            st.success("탐구했어요!")

    def render_create(self, repo=None):
        st.write("손님을 위한 피자 주문서를 만들어 보세요.")
        shape = st.radio("피자 모양", ["circle", "rectangle", "star", "hexagon"],
                         horizontal=True, key="fraction_create_shape",
                         format_func=lambda value: {"circle": "원", "rectangle": "네모",
                                                    "star": "별", "hexagon": "육각형"}[value])
        left, middle, right = st.columns([1, 1, 1])
        if "fraction_create_parts" not in st.session_state:
            st.session_state.fraction_create_parts = 4
        with left:
            if st.button("조각 줄이기", key="fraction_create_minus", use_container_width=True):
                st.session_state.fraction_create_parts = max(2, st.session_state.fraction_create_parts - 1)
        with middle:
            st.markdown(f"### {st.session_state.fraction_create_parts}조각")
        with right:
            if st.button("조각 늘리기", key="fraction_create_plus", use_container_width=True):
                st.session_state.fraction_create_parts = min(10, st.session_state.fraction_create_parts + 1)
        parts = st.session_state.fraction_create_parts
        if "fraction_create_filled" not in st.session_state:
            st.session_state.fraction_create_filled = []
        result = fraction_board(shape, parts, st.session_state.fraction_create_filled,
                                key="fraction_create_board")
        if isinstance(result, dict):
            st.session_state.fraction_create_filled = sorted(set(result.get("filled", [])))
        filled = st.session_state.fraction_create_filled
        title = st.text_input("주문서 이름", value="내가 만든 피자")
        if st.button("공유 코드 만들기", use_container_width=True):
            data = {
                "schema_version": 1, "room": self.meta["id"], "title": title.strip(),
                "payload": {"whole": {"shape": shape, "parts": parts}, "filled": filled},
            }
            valid, reason = validate_creation(data)
            if not valid:
                st.warning(reason)
                return
            code = encode_share_code(data)
            if "fraction_artworks" not in st.session_state:
                st.session_state.fraction_artworks = []
            st.session_state.fraction_artworks = [
                item for item in st.session_state.fraction_artworks
                if item["title"] != data["title"]
            ] + [data]
            record_activity(
                room=self.meta["id"], mode="create",
                problem_id=None, submitted_answer=data["payload"],
                is_correct=True,
            )
            st.success("주문서 공유 코드를 만들었어요!")
            st.code(code)
        artworks = st.session_state.get("fraction_artworks", [])
        if artworks:
            chosen = st.selectbox(
                "내 작품",
                range(len(artworks)),
                format_func=lambda index: artworks[index]["title"],
                key="fraction_artwork_choice",
            )
            if st.button("이 주문서 풀어 보기", use_container_width=True):
                artwork = artworks[chosen]
                payload = artwork["payload"]
                artwork_problem = {
                    "id": f"friend-{len(payload['filled'])}-{payload['whole']['parts']}",
                    "type": "friend_order",
                    "difficulty": "easy",
                    "parts": payload["whole"]["parts"],
                    "filled": len(payload["filled"]),
                    "shape": payload["whole"]["shape"],
                    "fractions": [{"numerator": len(payload["filled"]), "denominator": payload["whole"]["parts"]}],
                }
                allowed, reason = is_allowed_problem(artwork_problem)
                if not allowed:
                    st.warning(reason)
                    return
                st.session_state.fraction_problem = artwork_problem
                st.session_state[f"mode_{self.meta['id']}"] = "풀기"
                st.rerun()

    def render_solve(self, repo):
        difficulty = self._difficulty()
        fixed = load_fixed_problems()
        if "fraction_problem" not in st.session_state:
            pool = [p for p in fixed if p["difficulty"] in {
                "easy": ["easy"], "medium": ["easy", "medium"],
                "hard": ["medium", "hard"],
            }[difficulty] and is_allowed_problem(p)[0]]
            st.session_state.fraction_problem = random.choice(pool or fixed or [
                generate_problem(difficulty)
            ])
        problem = st.session_state.fraction_problem
        kind = problem["type"]
        st.subheader("주문 받기")
        st.write({
            "read_picture": "이 그림에서 칠한 조각을 분수로 써 주세요.",
            "color_it": "분수만큼 그림을 칠해 주세요.",
            "read_aloud": "이 분수를 바르게 읽은 말을 골라 주세요.",
            "same_whole_diff_shape": "같은 분수를 다른 모양에 나타내 주세요.",
            "equal_check": "조각 크기를 살펴보고 분수로 나타낼 수 있는지 골라 주세요.",
            "friend_order": "친구의 주문서에서 칠한 조각을 분수로 써 주세요.",
        }.get(kind, "분수를 풀어 주세요."))

        answer: dict = {}
        if kind == "friend_order":
            code = st.text_input("친구 공유 코드 붙여넣기", key="fraction_friend_code")
            if not code:
                st.info("공유 코드를 넣어 친구 주문서를 풀어 보세요.")
                return
            try:
                chosen = decode_share_code(code)
                valid, reason = validate_creation(chosen)
                if not valid or chosen.get("room") != self.meta["id"]:
                    st.warning(reason if not valid else "분수 공방 작품 코드가 아니에요.")
                    return
            except ValueError as error:
                st.warning(str(error))
                return
            payload = chosen["payload"]
            parts = int(payload["whole"]["parts"])
            filled = len(payload["filled"])
            problem = {**problem, "parts": parts, "filled": filled}
            allowed, reason = is_allowed_problem(problem)
            if not allowed:
                st.warning(reason)
                return
            st.write(f"그림에는 모두 {parts}조각이고 칠한 조각은 {filled}개예요.")
            numerator = st.number_input("분자", 0, parts, 0, 1, key="fw_friend_numerator")
            denominator = st.number_input("분모", 2, 10, parts, 1, key="fw_friend_denominator")
            answer = {"numerator": numerator, "denominator": denominator}
        elif kind == "read_picture":
            fraction_board(
                problem["shape"], problem["parts"],
                list(range(problem["filled"])),
                key=f"fw_read_picture_{problem['id']}",
            )
            if "fw_numerator" not in st.session_state:
                st.session_state.fw_numerator = 0
            if "fw_denominator" not in st.session_state:
                st.session_state.fw_denominator = 2
            st.markdown("분자")
            n_minus, n_value, n_plus = st.columns(3)
            with n_minus:
                if st.button("분자 -", use_container_width=True):
                    st.session_state.fw_numerator = max(0, st.session_state.fw_numerator - 1)
            with n_value:
                st.markdown(f"### {st.session_state.fw_numerator}")
            with n_plus:
                if st.button("분자 +", use_container_width=True):
                    st.session_state.fw_numerator = min(10, st.session_state.fw_numerator + 1)
            st.markdown("분모")
            d_minus, d_value, d_plus = st.columns(3)
            with d_minus:
                if st.button("분모 -", use_container_width=True):
                    st.session_state.fw_denominator = max(2, st.session_state.fw_denominator - 1)
            with d_value:
                st.markdown(f"### {st.session_state.fw_denominator}")
            with d_plus:
                if st.button("분모 +", use_container_width=True):
                    st.session_state.fw_denominator = min(10, st.session_state.fw_denominator + 1)
            numerator = st.session_state.fw_numerator
            denominator = st.session_state.fw_denominator
            answer = {"numerator": numerator, "denominator": denominator}
        elif kind in {"color_it", "same_whole_diff_shape"}:
            pieces = fraction_board(problem["shape"], problem["parts"], [],
                                    key=f"fw_answer_{problem['id']}")
            answer = {"filled": pieces.get("filled", []) if isinstance(pieces, dict) else []}
        elif kind == "read_aloud":
            choices = [f"{problem['parts']}분의 {problem['filled']}",
                       f"{problem['filled']}분의 {problem['parts']}",
                       f"{problem['parts']}분의 {problem['parts'] - problem['filled']}"]
            answer = {"choice": st.radio("읽는 법", choices, horizontal=False)}
        elif kind == "equal_check":
            st.markdown(
                '<svg width="320" height="120" viewBox="0 0 320 120">'
                '<rect x="10" y="20" width="300" height="80" rx="12" fill="#fff7d9" stroke="#7c3f2a" stroke-width="3"/>'
                '<rect x="10" y="20" width="45" height="80" fill="#e97b35"/>'
                '<rect x="55" y="20" width="70" height="80" fill="#fff7d9"/>'
                '<rect x="125" y="20" width="185" height="80" fill="#e97b35"/>'
                '</svg>',
                unsafe_allow_html=True,
            )
            answer = {"can_fraction": not st.radio(
                "분수로 나타낼 수 있나요?",
                ["네, 나타낼 수 있어요", "아니요, 조각 크기가 같지 않아요"],
            ).startswith("아니")}

        if st.button("확인하기", use_container_width=True, key="fraction_submit"):
            correct, tags = grade_fraction(problem, answer)
            hints = st.session_state.get("hints_fraction_workshop", 0)
            record_activity(
                room=self.meta["id"], mode="solve", problem_id=problem["id"],
                submitted_answer=answer, is_correct=correct,
                attempt_no=st.session_state.get("fraction_attempt", 1),
                hints_used=hints, misconception_tags=tags,
            )
            if correct:
                st.session_state.fraction_attempt = 1
                st.session_state.fraction_hint_stage = 0
                st.success("정답이에요!")
            else:
                st.info("아깝다! 전체가 몇 조각인지 같이 세어 볼까요?")
                st.session_state.fraction_attempt = st.session_state.get("fraction_attempt", 1) + 1
                hint_stage = min(3, st.session_state.get("fraction_hint_stage", 0) + 1)
                st.session_state.fraction_hint_stage = hint_stage
                hints = max(hints, hint_stage)
                if hint_stage == 1:
                    st.write("전체 조각은 몇 개일까요? 칠한 조각은 몇 개일까요?")
                elif hint_stage == 2:
                    st.write("전체 조각에 1번부터 번호를 붙여 보고 칠한 조각과 비교해 보세요.")
                    st.write(" ".join(str(index) for index in range(1, problem["parts"] + 1)))
                else:
                    st.write("풀이: 전체 조각 수를 분모에, 칠한 조각 수를 분자에 놓아요.")
                    st.session_state.pop("fraction_problem", None)
                if tags:
                    st.caption("힌트: 그림에서 칠한 조각과 전체 조각을 따로 세어 봐요.")
            self._adjust_difficulty(correct)
            if st.session_state.get("fraction_workshop_streak", 0) <= -3:
                if st.button("탐구 모드에서 같이 볼까요?", use_container_width=True):
                    st.session_state[f"mode_{self.meta['id']}"] = "탐구"
                    st.rerun()
            st.session_state.pop("fraction_problem", None)
