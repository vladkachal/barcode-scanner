from __future__ import annotations

import asyncio
import logging

from contextlib import suppress
from dataclasses import dataclass
from typing import TYPE_CHECKING

from telegram.constants import ChatAction

if TYPE_CHECKING:
    from telegram import Update
    from telegram.ext import ContextTypes

from ..filters import is_target_thread
from ..services.photo_processor import PhotoProcessingService
from ..utils.user_messages_buffer import UserMessagesBuffer

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class PhotoResult:
    order: str | None
    barcode: str | None
    link: str


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    if not message or not is_target_thread(message):
        logger.debug(
            "Message not in required thread: chat_id=%s thread_id=%s",
            message.chat_id,
            message.message_thread_id,
        )
        return

    user_id = message.from_user.id
    logger.info("Photo received from user %s", user_id)

    buffer: UserMessagesBuffer = context.application.bot_data.setdefault(
        "user_messages_buffer", UserMessagesBuffer()
    )

    if not buffer.is_user_exist(user_id):
        buffer.set_user(user_id)

    buffer.add(user_id, message)

    job_name = f"photo_handler_send_final_answer_{user_id}"
    current_jobs = context.job_queue.get_jobs_by_name(job_name)
    for job in current_jobs:
        job.schedule_removal()

    context.job_queue.run_once(
        photo_handler_send_final_answer,
        when=UserMessagesBuffer.WAIT_TIME,
        data={
            "chat_id": message.chat_id,
            "message_thread_id": message.message_thread_id,
            "user": {
                "id": user_id,
                "username": message.from_user.username,
            },
        },
        name=job_name,
    )


async def photo_handler_send_final_answer(context: ContextTypes.DEFAULT_TYPE) -> None:
    data = context.job.data
    chat_id = data["chat_id"]
    message_thread_id = data["message_thread_id"]
    user = data["user"]

    buffer = context.bot_data.get("user_messages_buffer")
    messages = buffer.pop(user["id"])

    results = await asyncio.gather(
        *[
            PhotoProcessingService.process_photo(context, message)
            for message in messages
        ]
    )

    results = [
        PhotoResult(
            order=r.order,
            barcode=r.barcode,
            link=m.link,
        )
        for r, m in zip(results, messages, strict=True)
    ]

    response_text = format_result(results)
    await context.bot.send_message(
        chat_id=chat_id,
        message_thread_id=message_thread_id,
        text=response_text,
        reply_to_message_id=messages[0].message_id,
    )

    sheets = context.application.bot_data["google_sheets_client"]
    records = sheets.build_sheet_records(
        user_id=user["id"],
        username=user["username"],
        results=results,
    )
    await sheets.append_rows(records)


def format_result(results: list[PhotoResult]) -> str:
    return (
        f"Обработано изображений: {sum(1 for _ in results)}\n"
        f"Распознано номеров заказов: {sum(1 for r in results if r.order)}\n"
        f"Распознано штрихкодов и/или qr-кодов: {sum(1 for r in results if r.barcode)}"
        "\n"
        + "\n".join(f"{r.order or '-'} : {r.barcode or '-'}" for r in results)
    )
