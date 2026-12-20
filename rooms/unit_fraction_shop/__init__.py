"""단위분수 가게의 탐구, 만들기, 풀기 화면."""

import random
import time

import streamlit as st

from components.unit_block_board import unit_block_board
from core.models import validate_creation
from rooms.base import Room
from rooms.unit_fraction_shop.problems import (
    generate_problem,
    grade_unit,
    load_fixed_problems,
)


class UnitFractionShop(Room):
    meta = {
        "id": "unit_fraction_shop",
        "name": "단위분수 가게",
        "theme": "🧁",
        "mascot": "🐻",
        "summary": "1/n 조각을 모아 k/n을 알아봐요.",
        "purpose": "단위분수 가게예요. 작은 조각 1/4을 모으면 어떤 분수가 되는지 알아볼까요?",
        "goal": "1/n이 k개 모이면 k/n이에요.",
        "mascot_image": "assets/mascot_smile.svg",
        "theme_color": "#f7b2bd",
    }

    def _difficulty(self) -> str:
        key = "unit_fraction_shop_difficulty"
        names = {"easy": "쉬움", "medium": "보통", "hard": "도전"}
        levels = ["easy", "medium", "hard"]
        if key not in st.session_state:
            st.session_state[key] = "easy"
        chosen = st.selectbox("난이도", levels, index=levels.index(st.session_state[key]),
                              format_func=lambda value: names[value],
                              key="unit_difficulty_select")
        st.session_state[key] = chosen
        return chosen

    def _adjust(self, correct: bool) -> None:
        streak_key = "unit_fraction_streak"
        streak = st.session_state.get(streak_key, 0)
        streak = streak + 1 if correct else -1
        levels = ["easy", "medium", "hard"]
        key = "unit_fraction_shop_difficulty"
        if correct and streak >= 3:
            index = levels.index(st.session_state[key])
            st.session_state[key] = levels[min(2, index + 1)]
            streak = 0
        elif not correct and streak <= -2:
            index = levels.index(st.session_state[key])
            st.session_state[key] = levels[max(0, index - 1)]
        st.session_state[streak_key] = streak

    def _stage(self) -> int:
        key = "unit_fraction_stage"
        if key not in st.session_state:
            st.session_state[key] = 1
        if st.button("다음 단계 보기", use_container_width=True):
            st.session_state[key] = min(3, st.session_state[key] + 1)
        return st.session_state[key]

    def render_explore(self, repo):
        st.write("조각을 하나씩 올려 보세요.")
        n = st.slider("n", 2, 10, st.session_state.get("unit_explore_n", 4), 1,
                      key="unit_explore_n")
        if "unit_explore_placed" not in st.session_state:
            st.session_state.unit_explore_placed = 0
        st.session_state.unit_explore_placed = min(n, st.session_state.unit_explore_placed)
        result = unit_block_board(n, st.session_state.unit_explore_placed,
                                  key="unit_explore_board", stage=self._stage())
        if isinstance(result, dict):
            st.session_state.unit_explore_placed = result.get("placed", 0)
            st.session_state.unit_explore_n = result.get("n", n)
        placed = st.session_state.unit_explore_placed
        if placed == n:
            st.success("전체 케이크(1)가 완성!")
        st.caption("1/n 조각이 몇 개 모이면 어떤 분수가 될까요?")
        if st.button("탐구 기록 남기기", key="unit_explore_save", use_container_width=True):
            repo.save_log({
                "student_id": st.session_state.student["id"],
                "room_id": self.meta["id"], "mode": "explore",
                "problem_id": None, "submitted_answer": {"n": n, "placed": placed},
                "is_correct": True, "attempt_no": 1, "hints_used": 0,
                "duration_sec": 0, "misconception_tags": [],
            })
            st.success("탐구했어요!")

    def render_create(self, repo):
        st.write("나만의 케이크 레시피를 만들어 보세요.")
        n = st.slider("단위분수의 크기 n", 2, 10, st.session_state.get("unit_create_n", 4), 1,
                      key="unit_create_n")
        k = st.number_input("올릴 조각 수 k", 1, n, min(1, n), 1, key="unit_create_k")
        result = unit_block_board(n, int(k), key="unit_create_board")
        if isinstance(result, dict):
            k = result.get("placed", k)
        title = st.text_input("레시피 이름", value="내 케이크 레시피")
        if st.button("레시피 저장", use_container_width=True):
            student = st.session_state.student
            data = {
                "schema_version": 1, "room": self.meta["id"], "title": title.strip(),
                "payload": {"n": int(n), "k": int(k)},
                "author_student_id": student["id"], "class_code": student["class_code"],
            }
            valid, reason = validate_creation(data, student["id"], student["class_code"])
            if not valid:
                st.warning(reason)
                return
            repo.save_creation({
                "student_id": student["id"], "class_code": student["class_code"],
                "room_id": self.meta["id"], "payload": data["payload"],
                "title": data["title"], "is_hidden": False,
            })
            st.success("레시피를 저장했어요!")

    def render_solve(self, repo):
        difficulty = self._difficulty()
        student = st.session_state.student
        fixed = load_fixed_problems()
        if "unit_problem" not in st.session_state:
            pool = [p for p in fixed if p["difficulty"] in {
                "easy": ["easy"], "medium": ["easy", "medium"],
                "hard": ["medium", "hard"],
            }[difficulty]]
            st.session_state.unit_problem = random.choice(pool or fixed or [generate_problem(difficulty)])
        problem = st.session_state.unit_problem
        kind = problem["type"]
        n, k = int(problem["n"]), int(problem["k"])
        st.subheader("주문 받기")
        prompts = {
            "count_to_fraction": f"1/{n}이 {k}개면 어떤 분수?",
            "fraction_to_count": f"{k}/{n}은 1/{n}이 몇 개?",
            "how_many_for_whole": f"1/{n}이 몇 개 모이면 케이크 한 판(1)?",
            "build_it": f"{k}/{n}을 블록으로 만들어 주세요.",
            "unit_or_not": "여러 분수 카드 중 단위분수만 골라 주세요.",
            "friend_recipe": "친구 레시피를 분수로 나타내 주세요.",
        }
        st.write(prompts[kind])
        answer: dict = {}
        if kind == "count_to_fraction":
            answer["numerator"] = st.number_input("분자", 0, n, 0, 1, key="unit_num")
            answer["denominator"] = st.number_input("분모", 2, 10, n, 1, key="unit_den")
        elif kind in {"fraction_to_count", "how_many_for_whole"}:
            answer["count"] = st.number_input("개수", 1, 10, 1, 1, key="unit_count")
        elif kind == "build_it":
            result = unit_block_board(n, k, key=f"unit_answer_{problem['id']}")
            answer["placed"] = result.get("placed", k) if isinstance(result, dict) else k
        elif kind == "unit_or_not":
            cards = [f"1/{n}", f"{k}/{n}", f"1/{n + 1}" if n < 10 else f"{k - 1}/{n}"]
            chosen = st.multiselect("단위분수를 골라 주세요", cards)
            answer["chosen"] = chosen
            answer["wrong_unit_fraction"] = any(card.startswith("2/") or "/" in card and not card.startswith("1/") for card in chosen)
        elif kind == "friend_recipe":
            creations = repo.list_creations(student["class_code"], self.meta["id"])
            if not creations:
                st.info("먼저 만들기에서 레시피를 저장해 보세요.")
                return
            chosen = st.selectbox("친구 레시피", creations, format_func=lambda item: item["title"])
            payload = chosen["payload"]
            n, k = int(payload["n"]), int(payload["k"])
            answer["numerator"] = st.number_input("분자", 0, n, 0, 1, key="friend_unit_num")
            answer["denominator"] = st.number_input("분모", 2, 10, n, 1, key="friend_unit_den")
            problem = {**problem, "n": n, "k": k}

        if st.button("확인하기", use_container_width=True, key="unit_submit"):
            correct, tags = grade_unit(problem, answer)
            hints = st.session_state.get("hints_unit_fraction_shop", 0)
            repo.save_log({
                "student_id": student["id"], "room_id": self.meta["id"], "mode": "solve",
                "problem_id": problem["id"], "submitted_answer": answer,
                "is_correct": correct, "attempt_no": st.session_state.get("unit_attempt", 1),
                "hints_used": hints, "duration_sec": 0, "misconception_tags": tags,
            })
            if correct:
                st.session_state.unit_attempt = 1
                st.success("정답이에요!")
            else:
                st.info("아깝다! 1/n 조각을 하나씩 세어 볼까요?")
                st.session_state.unit_attempt = st.session_state.get("unit_attempt", 1) + 1
            self._adjust(correct)
            if st.session_state.get("unit_fraction_streak", 0) <= -3:
                if st.button("탐구 모드에서 같이 볼까요?", use_container_width=True):
                    st.session_state[f"mode_{self.meta['id']}"] = "탐구"
                    st.rerun()
            st.session_state.pop("unit_problem", None)
