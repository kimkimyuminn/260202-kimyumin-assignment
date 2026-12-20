"""학생 로그인과 첫 PIN 만들기 화면."""

import streamlit as st

from core.models import valid_nickname

AVATARS = {
    "곰": ("🐻", "assets/avatar_bear.svg"),
    "토끼": ("🐰", "assets/avatar_rabbit.svg"),
    "고양이": ("🐱", "assets/avatar_cat.svg"),
    "개구리": ("🐸", "assets/avatar_frog.svg"),
    "여우": ("🦊", "assets/avatar_fox.svg"),
    "판다": ("🐼", "assets/avatar_panda.svg"),
}


def render_login(repo) -> None:
    st.title("🧪 분수 탐구실")
    if st.button("학생 화면으로 돌아가기", key="student_login_to_student", use_container_width=False):
        st.session_state.page = "login"
        st.session_state.pop("pending_signup", None)
        st.rerun()
    st.subheader("반 코드와 내 번호를 넣어 보세요.")
    with st.form("student_login"):
        code = st.text_input("반 코드", max_chars=6).strip().upper()
        number = st.number_input("내 번호", min_value=1, max_value=40, step=1)
        pin = st.text_input("네 자리 PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("들어가기", use_container_width=True)
    if submitted:
        try:
            classroom = repo.get_class(code)
            if not classroom:
                st.error("학급 코드를 다시 확인해 보세요")
            elif number > classroom.get("student_count", 40):
                st.error("내 번호가 반 인원보다 커요. 선생님께 확인해 주세요.")
            elif len(pin) != 4 or not pin.isdigit():
                st.error("PIN은 숫자 네 자리로 넣어 주세요.")
            elif repo.get_student(code, int(number)):
                student = repo.authenticate_student(code, int(number), pin)
                if student:
                    st.session_state.student = student
                    st.session_state.pop("pending_signup", None)
                    st.session_state.page = "map"
                    st.rerun()
                else:
                    st.error("PIN이 맞지 않아요")
            else:
                st.session_state.pending_signup = {
                    "class_code": code, "number": int(number), "pin": pin,
                }
                st.rerun()
        except Exception:
            st.error("지금은 들어갈 수 없어요. 선생님께 알려 주세요.")

    pending = st.session_state.get("pending_signup")
    if pending:
        st.markdown("### 첫 가입 안내")
        st.info("이 번호는 처음 쓰는 번호예요. PIN을 새로 정했어요.")
        nickname = st.text_input("별명", max_chars=12, key="signup_nickname")
        choice = st.radio("아바타", list(AVATARS), horizontal=True, key="signup_avatar")
        emoji, image_path = AVATARS[choice]
        st.image(image_path, width=92, caption=f"내 아바타: {choice}")
        if st.button("내 자리 만들기", use_container_width=True):
            if not valid_nickname(nickname):
                st.warning("별명을 1~12글자로 적어 주세요.")
            else:
                try:
                    student = repo.create_student(
                        pending["class_code"], pending["number"], pending["pin"],
                        nickname.strip(), emoji,
                    )
                    st.session_state.student = student
                    st.session_state.pop("pending_signup", None)
                    st.session_state.page = "map"
                    st.rerun()
                except Exception:
                    st.error("자리를 만들지 못했어요. 선생님께 알려 주세요.")
