from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.recognition.service import process_image_async

from ..utils.file_downloader import download_photo

if TYPE_CHECKING:
    from telegram import Message
    from telegram.ext import CallbackContext


@dataclass
class ProcessPhotoResult:
    order: str
    barcode: str


class PhotoProcessingService:
    @staticmethod
    async def process_photo(
        context: CallbackContext,
        message: Message,
    ) -> ProcessPhotoResult:
        photo = message.photo[-1]
        photo_path = await download_photo(context.bot, photo)

        try:
            result = await process_image_async(photo_path)
        finally:
            photo_path.unlink(missing_ok=True)

        return ProcessPhotoResult(
            order=result.order,
            barcode=result.barcode,
        )
