from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL import Image


@dataclass(slots=True)
class ImageContext:
    original: Image.Image
    current: Image.Image

    barcode: str = ""
    order: str = ""

    meta: dict = field(default_factory=dict)


@dataclass(slots=True)
class RecognitionResult:
    barcode: str
    order: str
