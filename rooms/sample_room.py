"""조각을 칠하고, 저장하고, 다시 문제로 내는 검증용 방."""

import time

import streamlit as st

from components.fraction_canvas import fraction_canvas
from core.curriculum import is_allowed_problem
from core.models import validate_creation
from rooms.base import Room


class SampleRoom(Room):
    meta = {
        "id": "sample_room", "name": "조각 칠하기 연습방", "theme": "🎨",
        "mascot": "🐻", "summary": "원 조각을 칠하고 저장해요.",
        "mascot_image": "assets/mascot_smile.svg",
        "purpose": "원을 똑같이 나누고, 칠한 부분을 살펴봐요.",
        "goal": "칠한 조각 수를 세어 봐요.",
    }

    def _canvas(self):
        parts_key = "sample_parts"
        filled_key = "sample_filled"
        if parts_key not in st.session_state:
            st.session_state[parts_key] = 4
        if filled_key not in st.session_state:
            st.session_state[filled_key] = []
        parts = st.select_slider("원을 몇 조각으로 나눌까?", options=list(range(2, 13)),
                                 key="sample_parts_control")
        st.session_state[parts_key] = parts
        result = fraction_canvas(parts, st.session_state[filled_key], key="sample_canvas")
        if isinstance(result, dict):
            values = result.get("filled", [])
            st.session_state[filled_key] = sorted({
                n for n in values if isinstance(n, int) and not isinstance(n, bool)
                and 0 <= n < parts
            })
        filled = st.session_state[filled_key]
        st.markdown("### 그림 · 수직선 · 숫자")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.caption("그림")
            st.write(f"🟠 {len(filled)}개 조각을 칠했어요.")
        with col2:
            st.caption("수직선")
            st.markdown(f"**0** ───●{'─' * min(10, len(filled))}─── **{parts}**")
        with col3:
            st.caption("숫자")
            st.markdown(f"## {len(filled)} / {parts}")
        return parts, filled

    def render_explore(self, repo):
        st.write("조각을 눌러 칠해 보세요. 점수는 없어요.")
        self._canvas()

    def render_create(self, repo):
        st.write("내가 만든 그림을 저장해 볼까요?")
        parts, filled = self._canvas()
        title = st.text_input("작품 이름", value="내가 만든 원")
        if st.button("작품 저장", use_container_width=True):
            student = st.session_state.student
            data = {
                "schema_version": 1, "room": self.meta["id"], "title": title.strip(),
                "payload": {"whole": {"shape": "circle", "parts": parts}, "filled": filled},
                "author_student_id": student["id"], "class_code": student["class_code"],
            }
            valid, reason = validate_creation(data, student["id"], student["class_code"])
            if not valid:
                st.warning(reason)
                return
            try:
                repo.save_creation({
                    "student_id": student["id"], "class_code": student["class_code"],
                    "room_id": self.meta["id"], "payload": data["payload"],
                    "title": data["title"], "is_hidden": False,
                })
                st.success("작품을 저장했어요. 풀기에서 다시 불러올 수 있어요!")
            except Exception:
                st.error("저장하지 못했어요. 선생님께 알려 주세요.")

    def render_solve(self, repo):
        student = st.session_state.student
        try:
            creations = repo.list_creations(student["class_code"], self.meta["id"])
        except Exception:
            st.error("작품을 가져오지 못했어요. 선생님께 알려 주세요.")
            return
        if not creations:
            st.info("먼저 만들기에서 작품을 저장해 보세요.")
            return
        chosen = st.selectbox("풀 작품을 골라 보세요.", creations,
                              format_func=lambda item: item["title"])
        parts = int(chosen["payload"]["whole"]["parts"])
        filled = chosen["payload"].get("filled", [])
        st.write(f"🐻 “이 그림에서 칠한 조각은 몇 개일까?”")
        st.markdown(f"**그림**　{len(filled)}개 칠함　|　**수직선**　0 ─ ● ─ {parts}"
                    f"　|　**숫자**　? / {parts}")
        answer = st.number_input("칠한 조각 수", min_value=0, max_value=parts, step=1,
                                 key=f"answer_{chosen['id']}")
        if st.button("확인하기", use_container_width=True):
            problem = {"type": "count", "fractions": [
                {"numerator": len(filled), "denominator": parts}]}
            allowed, reason = is_allowed_problem(problem)
            if not allowed:
                st.error(f"이 문제는 아직 낼 수 없어요. {reason}")
                return
            correct = int(answer) == len(filled)
            try:
                repo.save_log({
                    "student_id": student["id"], "room_id": self.meta["id"],
                    "mode": "solve", "problem_id": chosen["id"],
                    "submitted_answer": {"count": int(answer)}, "is_correct": correct,
                    "attempt_no": 1, "hints_used": st.session_state.get("hints_sample_room", 0),
                    "duration_sec": 0, "misconception_tags": [],
                })
            except Exception:
                st.error("기록을 남기지 못했어요. 그래도 답은 살펴볼 수 있어요.")
            if correct:
                st.success("잘 살펴봤어요! 다시 다른 작품도 풀어 볼까요?")
            else:
                st.info("다시 해볼까? 칠해진 조각을 하나씩 짚어 세어 봐요.")
