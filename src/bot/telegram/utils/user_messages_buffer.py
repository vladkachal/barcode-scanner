from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from telegram import Message


class UserMessagesBuffer:
    WAIT_TIME = 5  # seconds

    def __init__(self) -> None:
        self._storage: dict[int, list[Message]] = {}

    def set_user(self, user_id: int) -> None:
        self._storage[user_id] = []

    def is_user_exist(self, user_id: int) -> bool:
        return user_id in self._storage

    def add(self, user_id: int, message: Message) -> None:
        self._storage[user_id].append(message)

    def pop(self, user_id: int) -> list[Message]:
        return self._storage.pop(user_id, [])
