from __future__ import annotations

from typing import TYPE_CHECKING

from telegram.ext import MessageHandler, filters

if TYPE_CHECKING:
    from telegram.ext import Application

from .photo_handler import photo_handler


def register_handlers(application: Application) -> None:
    application.add_handler(MessageHandler(filters.PHOTO, photo_handler))
