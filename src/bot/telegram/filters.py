from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from telegram import Message

from src.core.config import settings


def is_target_thread(message: Message) -> bool:
    return message.message_thread_id == settings.tg_target_thread_id
