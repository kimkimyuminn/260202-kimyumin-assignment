"""Supabase가 없으면 UI 검사용 메모리 저장소를 사용합니다."""

from __future__ import annotations

import secrets
from typing import Any
from uuid import uuid4

import streamlit as st

from core.security import hash_pin, verify_pin

_memory: "MemoryRepository | None" = None


class MemoryRepository:
    """서버가 재시작되기 전까지 자료를 보관하는 개발용 저장소."""

    def __init__(self) -> None:
        self.classes: dict[str, dict[str, Any]] = {}
        self.students: dict[str, dict[str, Any]] = {}
        self.logs: list[dict[str, Any]] = []
        self.creations: dict[str, dict[str, Any]] = {}

    def create_class(self, code: str, student_count: int) -> dict[str, Any]:
        record = {"class_code": code, "open_rooms": [], "student_count": student_count}
        self.classes[code] = record
        return record

    def get_class(self, code: str) -> dict[str, Any] | None:
        return self.classes.get(code)

    def set_open_rooms(self, code: str, room_ids: list[str]) -> None:
        self.classes[code]["open_rooms"] = room_ids

    def get_student(self, code: str, number: int) -> dict[str, Any] | None:
        return next((s for s in self.students.values()
                     if s["class_code"] == code and s["number"] == number), None)

    def list_students(self, code: str) -> list[dict[str, Any]]:
        return [s for s in self.students.values() if s["class_code"] == code]

    def create_student(self, code: str, number: int, pin: str, nickname: str,
                       avatar: str) -> dict[str, Any]:
        pin_hash, salt = hash_pin(pin)
        student = {
            "id": str(uuid4()), "class_code": code, "number": number,
            "pin_hash": pin_hash, "pin_salt": salt,
            "nickname": nickname, "avatar": avatar,
        }
        self.students[student["id"]] = student
        return student

    def authenticate_student(self, code: str, number: int, pin: str) -> dict[str, Any] | None:
        student = self.get_student(code, number)
        if student and verify_pin(pin, student["pin_hash"], student["pin_salt"]):
            return student
        return None

    def reset_pin(self, code: str, number: int, new_pin: str) -> None:
        student = self.get_student(code, number)
        if student:
            student["pin_hash"], student["pin_salt"] = hash_pin(new_pin)

    def save_log(self, record: dict[str, Any]) -> dict[str, Any]:
        saved = {"id": str(uuid4()), **record}
        self.logs.append(saved)
        return saved

    def logs_for_class(self, code: str) -> list[dict[str, Any]]:
        ids = {s["id"] for s in self.students.values() if s["class_code"] == code}
        return [log for log in self.logs if log["student_id"] in ids]

    def save_creation(self, record: dict[str, Any]) -> dict[str, Any]:
        saved = {"id": str(uuid4()), **record}
        self.creations[saved["id"]] = saved
        return saved

    def list_creations(self, code: str, room_id: str | None = None) -> list[dict[str, Any]]:
        return [c for c in self.creations.values()
                if c["class_code"] == code and (room_id is None or c["room_id"] == room_id)
                and not c.get("is_hidden", False)]

    def all_creations(self, code: str) -> list[dict[str, Any]]:
        return [c for c in self.creations.values() if c["class_code"] == code]

    def set_creation_hidden(self, creation_id: str, hidden: bool) -> None:
        if creation_id in self.creations:
            self.creations[creation_id]["is_hidden"] = hidden

    def delete_creation(self, creation_id: str) -> None:
        self.creations.pop(creation_id, None)


class SupabaseRepository:
    """Supabase 테이블을 앱에서 쓰기 쉬운 함수로 감쌉니다."""

    def __init__(self, client: Any) -> None:
        self.client = client

    def create_class(self, code: str, student_count: int) -> dict[str, Any]:
        return self.client.table("classes").insert({
            "class_code": code, "open_rooms": [], "student_count": student_count,
        }).execute().data[0]

    def get_class(self, code: str) -> dict[str, Any] | None:
        rows = self.client.table("classes").select("*").eq("class_code", code).limit(1).execute().data
        return rows[0] if rows else None

    def set_open_rooms(self, code: str, room_ids: list[str]) -> None:
        self.client.table("classes").update({"open_rooms": room_ids}).eq("class_code", code).execute()

    def get_student(self, code: str, number: int) -> dict[str, Any] | None:
        rows = (self.client.table("students").select("*").eq("class_code", code)
                .eq("number", number).limit(1).execute().data)
        return rows[0] if rows else None

    def list_students(self, code: str) -> list[dict[str, Any]]:
        return (self.client.table("students").select("id,class_code,number,nickname,avatar")
                .eq("class_code", code).order("number").execute().data)

    def create_student(self, code: str, number: int, pin: str, nickname: str,
                       avatar: str) -> dict[str, Any]:
        pin_hash, salt = hash_pin(pin)
        return self.client.table("students").insert({
            "class_code": code, "number": number, "pin_hash": pin_hash, "pin_salt": salt,
            "nickname": nickname, "avatar": avatar,
        }).execute().data[0]

    def authenticate_student(self, code: str, number: int, pin: str) -> dict[str, Any] | None:
        student = self.get_student(code, number)
        if student and verify_pin(pin, student["pin_hash"], student["pin_salt"]):
            return student
        return None

    def reset_pin(self, code: str, number: int, new_pin: str) -> None:
        pin_hash, salt = hash_pin(new_pin)
        self.client.table("students").update({
            "pin_hash": pin_hash, "pin_salt": salt,
        }).eq("class_code", code).eq("number", number).execute()

    def save_log(self, record: dict[str, Any]) -> dict[str, Any]:
        return self.client.table("activity_logs").insert(record).execute().data[0]

    def logs_for_class(self, code: str) -> list[dict[str, Any]]:
        students = self.client.table("students").select("id,number").eq("class_code", code).execute().data
        if not students:
            return []
        ids = [row["id"] for row in students]
        rows = self.client.table("activity_logs").select("*").in_("student_id", ids).execute().data
        numbers = {row["id"]: row["number"] for row in students}
        for row in rows:
            row["number"] = numbers.get(row["student_id"])
        return rows

    def save_creation(self, record: dict[str, Any]) -> dict[str, Any]:
        return self.client.table("creations").insert(record).execute().data[0]

    def list_creations(self, code: str, room_id: str | None = None) -> list[dict[str, Any]]:
        query = self.client.table("creations").select("*").eq("class_code", code).eq("is_hidden", False)
        if room_id:
            query = query.eq("room_id", room_id)
        return query.order("created_at", desc=True).execute().data

    def all_creations(self, code: str) -> list[dict[str, Any]]:
        return (self.client.table("creations").select("*").eq("class_code", code)
                .order("created_at", desc=True).execute().data)

    def set_creation_hidden(self, creation_id: str, hidden: bool) -> None:
        self.client.table("creations").update({"is_hidden": hidden}).eq("id", creation_id).execute()

    def delete_creation(self, creation_id: str) -> None:
        self.client.table("creations").delete().eq("id", creation_id).execute()


def _configured_credentials() -> tuple[str, str] | None:
    try:
        url = st.secrets.get("supabase", {}).get("url")
        key = st.secrets.get("supabase", {}).get("key")
    except (FileNotFoundError, AttributeError):
        return None
    return (url, key) if url and key else None


def is_memory_mode() -> bool:
    return _configured_credentials() is None


@st.cache_resource
def _supabase_repository(url: str, key: str) -> SupabaseRepository:
    from supabase import create_client
    return SupabaseRepository(create_client(url, key))


def get_repository() -> MemoryRepository | SupabaseRepository:
    global _memory
    credentials = _configured_credentials()
    if credentials:
        return _supabase_repository(*credentials)
    if _memory is None:
        _memory = MemoryRepository()
    return _memory


def generate_class_code(repo: Any) -> str:
    """사용 중이지 않은 6자리 학급 코드를 만듭니다."""
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    for _ in range(20):
        code = "".join(secrets.choice(alphabet) for _ in range(6))
        if repo.get_class(code) is None:
            return code
    raise RuntimeError("학급 코드를 만들지 못했어요. 다시 눌러 주세요.")
