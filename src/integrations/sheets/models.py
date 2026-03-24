from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime


@dataclass(slots=True)
class SheetRecord:
    timestamp: datetime
    user_id: int
    username: str
    message_url: str | None
    order: str | None
    barcode: str | None
