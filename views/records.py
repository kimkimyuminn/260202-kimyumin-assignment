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

    room_stats = defaultdict(lambda: {"problems": set(), "correct": 0})
    misconception = Counter()
    dates = defaultdict(int)
    for record in records:
        room = str(record["방"])
        room_stats[room]["problems"].add(record["문제 ID"])
        room_stats[room]["correct"] += int(record["정오"])
        dates[str(record["시각"])[:10]] += int(record["정오"])
        for tag in record["오개념 코드"]:
            misconception[tag] += 1

    table = []
    for room, stats in room_stats.items():
        table.append({
            "방": room,
            "정답 수": stats["correct"],
            "도전한 문제 수": len(stats["problems"]),
        })
    st.dataframe(table, use_container_width=True, hide_index=True)

    st.subheader("자주 틀린 유형")
    if misconception:
        for tag, count in misconception.most_common(5):
            description = MISCONCEPTIONS.get(tag, {}).get("description", "다시 살펴볼 문제")
            st.write(f"- {description}: {count}번")
    else:
        st.write("아직 틀린 유형이 없어요.")

    st.subheader("성장 그래프")
    chart = [{"날짜": day, "정답 수": count} for day, count in sorted(dates.items())]
    if chart:
        st.bar_chart(chart, x="날짜", y="정답 수")

    output = io.StringIO()
    nickname = st.session_state.get("nickname", "별명 없음")
    writer = csv.writer(output)
    writer.writerow(["별명", "날짜"])
    writer.writerow([nickname, datetime.now().isoformat(timespec="seconds")])
    st.download_button(
        "내 기록 파일 저장",
        output.getvalue(),
        file_name="fraction-records.csv",
        mime="text/csv",
        use_container_width=True,
    )
