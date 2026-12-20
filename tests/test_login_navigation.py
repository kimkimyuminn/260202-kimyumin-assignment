from pathlib import Path

from db.client import MemoryRepository
from views.teacher import get_teacher_password_status


def test_teacher_password_missing_is_distinct_from_wrong():
    assert get_teacher_password_status({}, "입력값") == "missing"
    assert get_teacher_password_status({"teacher_password": "실제비밀번호"}, "틀린값") == "wrong"


def test_teacher_password_match_without_returning_password():
    assert get_teacher_password_status({"teacher_password": "실제비밀번호"}, "실제비밀번호") == "ok"


def test_memory_repository_distinguishes_existing_and_new_student():
    repo = MemoryRepository()
    repo.create_class("ABC234", 40)
    student = repo.create_student("ABC234", 1, "1234", "곰친구", "🐻")
    assert repo.get_student("ABC234", 1)["id"] == student["id"]
    assert repo.authenticate_student("ABC234", 1, "1234") is not None
    assert repo.authenticate_student("ABC234", 1, "9999") is None
    assert repo.get_student("ABC234", 2) is None


def test_readme_contains_first_run_order():
    text = Path("README.md").read_text(encoding="utf-8")
    assert "처음 실행하는 순서" in text
    assert "교사 비밀번호 설정" in text
    assert "학급 만들기" in text
    assert "학생 가입" in text


def test_login_and_memory_warning_text_is_present():
    login_text = Path("views/login.py").read_text(encoding="utf-8")
    app_text = Path("app.py").read_text(encoding="utf-8")
    assert "학급 코드를 다시 확인해 보세요" in login_text
    assert "PIN이 맞지 않아요" in login_text
    assert "처음은 이 번호예요" not in login_text
    assert "임시 저장 모드: 새로고침하면 기록이 사라져요" in app_text
