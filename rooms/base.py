"""모든 방이 따라야 하는 약속입니다."""

from abc import ABC, abstractmethod
from typing import Any


class Room(ABC):
    meta: dict[str, Any]

    @abstractmethod
    def render_explore(self, repo) -> None:
        """탐구 화면을 그립니다."""

    @abstractmethod
    def render_create(self, repo) -> None:
        """만들기 화면을 그립니다."""

    @abstractmethod
    def render_solve(self, repo) -> None:
        """풀기 화면을 그립니다."""
