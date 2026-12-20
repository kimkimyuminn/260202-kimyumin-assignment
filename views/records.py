"""session_state에 쌓인 학습 기록 보기와 CSV 저장."""

from collections import Counter, defaultdict
from datetime import datetime
import csv
import io

import streamlit as st

from core.misconceptions import MISCONCEPTIONS


def render_records() -> None:
    st.title("내 기록")
    records = st.session_state.get("activity_records", [])
    if not records:
        st.info("아직 푼 문제가 없어요.")
        return

    room_stats = defaultdict(lambda: {"problems": set(), "correct": 0, "tries": 0, "hints": 0})
    misconception = Counter()
    dates = defaultdict(int)
    for record in records:
        room = str(record["방"])
        room_stats[room]["problems"].add(record["문제 ID"])
        room_stats[room]["correct"] += int(record["정오"])
        room_stats[room]["tries"] += int(record["시도 횟수"])
        room_stats[room]["hints"] += int(record["힌트 단계"])
        dates[str(record["시각"])[:10]] += int(record["정오"])
        for tag in record["오개념 코드"]:
            misconception[tag] += 1

    table = []
    for room, stats in room_stats.items():
        table.append({
            "방": room,
            "정답 수": stats["correct"],
            "도전한 문제 수": len(stats["problems"]),
            "시도 수": stats["tries"],
            "힌트 사용 수": stats["hints"],
        })
    st.dataframe(table, use_container_width=True, hide_index=True)

    st.subheader("자주 틀린 유형")
    if misconception:
        for tag, count in misconception.most_common(5):
            record = MISCONCEPTIONS.get(tag, {})
            description = record.get("description", "다시 살펴볼 문제")
            st.write(f"- 이런 걸 더 연습해 볼까요? {description}: {count}번")
            if tag in {"COUNT_UNSHADED_AS_DENOM", "SWAP_NUM_DEN", "UNEQUAL_PARTS_OK"}:
                if st.button("분수 공방 탐구로 보기", key=f"mis_{tag}"):
                    st.session_state.active_room = "fraction_workshop"
                    st.session_state[f"mode_fraction_workshop"] = "탐구"
                    st.session_state.page = "room"
                    st.rerun()
            elif tag in {"NUM_AS_PARTS", "NUMBERLINE_COUNT_MARKS", "UNIT_FRACTION_MISREAD"}:
                if st.button("단위분수 가게 탐구로 보기", key=f"mis_{tag}"):
                    st.session_state.active_room = "unit_fraction_shop"
                    st.session_state[f"mode_unit_fraction_shop"] = "탐구"
                    st.session_state.page = "room"
                    st.rerun()
    else:
        st.write("아직 틀린 유형이 없어요.")

    st.subheader("성장 그래프")
    chart = [{"날짜": day, "정답 수": count} for day, count in sorted(dates.items())]
    if chart:
        st.bar_chart(chart, x="날짜", y="정답 수")

    output = io.StringIO()
    nickname = st.session_state.get("nickname", "별명 없음")
    writer = csv.writer(output)
    writer.writerow(["별명", "날짜", "방", "모드", "문제 ID", "제출 답", "정오", "시도 횟수", "힌트 단계", "걸린 시간", "오개념 코드"])
    for record in records:
        writer.writerow([
            nickname,
            record["시각"],
            record["방"],
            record["모드"],
            record["문제 ID"],
            str(record["제출 답"]),
            "정답" if record["정오"] else "오답",
            record["시도 횟수"],
            record["힌트 단계"],
            record["걸린 시간"],
            " ".join(record["오개념 코드"]),
        ])
    st.download_button(
        "내 기록 파일 저장",
        output.getvalue(),
        file_name="fraction-records.csv",
        mime="text/csv",
        use_container_width=True,
    )
