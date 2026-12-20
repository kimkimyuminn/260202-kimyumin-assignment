"""교사 진입, 학급 설정, 샘플 기록 대시보드."""

import csv
import io
from collections import Counter, defaultdict

import streamlit as st

from db.client import generate_class_code
from rooms.registry import ROOM_CLASSES
from core.misconceptions import MISCONCEPTIONS


def get_teacher_password_status(secrets_obj, entered_password: str) -> str:
    try:
        expected = secrets_obj.get("teacher_password")
    except (FileNotFoundError, AttributeError, KeyError):
        expected = None
    if not isinstance(expected, str) or not expected.strip():
        return "missing"
    if entered_password == expected:
        return "ok"
    return "wrong"


def render_teacher(repo) -> None:
    if st.button("학생 화면으로 돌아가기", key="teacher_to_student", use_container_width=False):
        st.session_state.pop("teacher_ok", None)
        st.session_state.pop("pending_signup", None)
        st.session_state.page = "login" if not st.session_state.get("student") else "map"
        st.rerun()

    st.title("🍎 선생님 도구")
    if not st.session_state.get("teacher_ok"):
        st.write("선생님 비밀번호를 넣어 주세요.")
        password = st.text_input("선생님 비밀번호", type="password")
        if st.button("확인"):
            try:
                status = get_teacher_password_status(st.secrets, password)
            except Exception:
                status = "missing"
            if status == "missing":
                st.error(
                    "관리자 설정이 필요해요\n"
                    "필요한 키: `teacher_password`\n"
                    "설정 위치: `.streamlit/secrets.toml` 또는 Streamlit Community Cloud의 Secrets"
                )
            elif status == "ok":
                st.session_state.teacher_ok = True
                st.rerun()
            else:
                st.error("비밀번호가 틀렸어요.")
        return

    st.success("선생님으로 들어왔어요.")
    if st.button("교사 화면 닫기"):
        st.session_state.pop("teacher_ok", None)
        st.session_state.page = "login"
        st.rerun()
    _create_class(repo)
    code = st.session_state.get("teacher_class_code")
    if not code:
        return
    st.divider()
    classroom = repo.get_class(code)
    st.subheader(f"반 코드: `{code}`")
    st.caption("학생에게 이 코드를 알려 주세요. 이름 대신 번호로 활동해요.")
    room_names = {
        room().meta["id"]: room().meta["name"] for room in ROOM_CLASSES
        if room().meta["id"] in {"fraction_workshop", "unit_fraction_shop"}
    }
    defaults = [rid for rid in room_names if rid in set(classroom.get("open_rooms", []))]
    selected = st.multiselect("열어 둘 방", list(room_names), default=defaults,
                              format_func=lambda room_id: room_names[room_id])
    if st.button("방 열기 설정 저장"):
        try:
            repo.set_open_rooms(code, selected)
            st.success("방을 저장했어요.")
        except Exception:
            st.error("저장하지 못했어요. 다시 해 볼까요?")

    _reset_pin(repo, code, classroom.get("student_count", 40))
    _dashboard(repo, code)
    _manage_creations(repo, code)


def _create_class(repo) -> None:
    with st.expander("새 반 만들기", expanded=not bool(st.session_state.get("teacher_class_code"))):
        count = st.number_input("학생 수", min_value=1, max_value=40, value=30, step=1)
        if st.button("반 만들기"):
            try:
                code = generate_class_code(repo)
                default_rooms = []
                repo.create_class(code, int(count))
                repo.set_open_rooms(code, default_rooms)
                st.session_state.teacher_class_code = code
                st.success(f"반을 만들었어요. 반 코드: {code}")
                st.rerun()
            except Exception:
                st.error("반을 만들지 못했어요. 잠시 뒤 다시 해 주세요.")


def _reset_pin(repo, code: str, student_count: int) -> None:
    with st.expander("학생 PIN 바꾸기"):
        number = st.number_input("학생 번호", min_value=1, max_value=student_count, step=1,
                                 key="reset_student_number")
        pin = st.text_input("새 네 자리 PIN", type="password", max_chars=4, key="reset_pin")
        if st.button("PIN 바꾸기"):
            if len(pin) != 4 or not pin.isdigit():
                st.warning("PIN은 숫자 네 자리로 넣어 주세요.")
            else:
                try:
                    if not repo.get_student(code, int(number)):
                        st.warning("아직 이 번호로 만든 자리가 없어요.")
                    else:
                        repo.reset_pin(code, int(number), pin)
                        st.success("PIN을 바꿨어요.")
                except Exception:
                    st.error("PIN을 바꾸지 못했어요.")


def _dashboard(repo, code: str) -> None:
    st.subheader("학생 기록")
    try:
        students = repo.list_students(code)
        logs = repo.logs_for_class(code)
    except Exception:
        st.error("기록을 가져오지 못했어요. 잠시 뒤 다시 열어 주세요.")
        return

    rooms = [
        room() for room in ROOM_CLASSES
        if room().meta["id"] in {"sample_room", "fraction_workshop", "unit_fraction_shop"}
    ]
    if not logs:
        st.info("아직 기록이 없어요. 샘플 방에서 작품을 풀면 여기에 보여요.")
    summary = defaultdict(lambda: {"tries": 0, "correct": 0, "hints": 0})
    room_tags = Counter()
    student_tags = Counter()
    for log in logs:
        key = (log.get("number"), log.get("room_id"))
        row = summary[key]
        row["tries"] += 1
        row["correct"] += int(bool(log.get("is_correct")))
        row["hints"] += int(log.get("hints_used") or 0)
        for tag in log.get("misconception_tags") or []:
            room_tags[(log.get("room_id"), tag)] += 1
            student_tags[(log.get("number"), tag)] += 1

    table = []
    for student in students:
        row = {"번호": student["number"]}
        for room in rooms:
            rid = room.meta["id"]
            values = summary[(student["number"], rid)]
            rate = round(100 * values["correct"] / values["tries"]) if values["tries"] else 0
            row[f"{room.meta['name']} 정답률"] = f"{rate}%"
            row[f"{room.meta['name']} 시도"] = values["tries"]
            row[f"{room.meta['name']} 힌트"] = values["hints"]
        table.append(row)
    if table:
        st.dataframe(table, use_container_width=True, hide_index=True)

    with st.expander("학생 한 명 자세히 보기"):
        if students:
            chosen = st.selectbox("학생 번호", [s["number"] for s in students])
            recent = [row for row in logs if row.get("number") == chosen]
            st.write("최근 기록")
            st.dataframe(recent[-10:][::-1], use_container_width=True, hide_index=True)
            tags = {tag: count for (number, tag), count in student_tags.items() if number == chosen}
            st.write("살펴볼 태그", tags or "아직 없어요.")

    room_tag_table = []
    for (room_id, tag), count in room_tags.items():
        room_name = room_names.get(room_id, room_id)
        record = MISCONCEPTIONS.get(tag, {})
        room_tag_table.append({
            "방": room_name,
            "오개념 코드": tag,
            "한국어 설명": record.get("description", "등록된 설명이 없어요."),
            "탐구 활동": record.get("activity", ""),
            "빈도": count,
        })
    st.write("방별 오개념")
    st.dataframe(room_tag_table or [{"방": "-", "오개념 코드": "-", "한국어 설명": "아직 없어요.", "탐구 활동": "-", "빈도": 0}],
                 use_container_width=True, hide_index=True)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["번호", *(
        f"{room.meta['name']} 정답률" for room in rooms)])
    writer.writeheader()
    for row in table:
        writer.writerow({key: value for key, value in row.items()
                         if key in writer.fieldnames})
    st.download_button("CSV 내려받기 (번호만)", output.getvalue(),
                       file_name="fraction_room_records.csv", mime="text/csv")


def _manage_creations(repo, code: str) -> None:
    with st.expander("작품 숨기기 또는 지우기"):
        try:
            creations = repo.all_creations(code)
        except Exception:
            st.error("작품 목록을 가져오지 못했어요.")
            return
        if not creations:
            st.caption("저장된 작품이 없어요.")
            return
        for creation in creations:
            label = f"{creation['title']} ({'숨김' if creation.get('is_hidden') else '보임'})"
            with st.container(border=True):
                st.write(label)
                first, second = st.columns(2)
                with first:
                    if st.button("숨김 상태 바꾸기", key=f"hide_{creation['id']}"):
                        try:
                            repo.set_creation_hidden(creation["id"], not creation.get("is_hidden", False))
                            st.rerun()
                        except Exception:
                            st.error("숨기지 못했어요.")
                with second:
                    if st.button("작품 지우기", key=f"delete_{creation['id']}"):
                        try:
                            repo.delete_creation(creation["id"])
                            st.rerun()
                        except Exception:
                            st.error("지우지 못했어요.")
