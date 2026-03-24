from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from telegram import Bot, File, PhotoSize

DOWNLOAD_DIR = Path("data")
DOWNLOAD_DIR.mkdir(exist_ok=True)


async def download_photo(bot: Bot, file: File | PhotoSize) -> Path:
    file_id = file.file_id
    file = await bot.get_file(file_id)
    file_path = DOWNLOAD_DIR / f"{file_id}.jpg"
    await file.download_to_drive(file_path)
    return file_path
