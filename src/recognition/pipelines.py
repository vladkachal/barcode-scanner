from __future__ import annotations

import re

from typing import TYPE_CHECKING, Protocol

import numpy as np
import pytesseract

from PIL import Image
from pyzbar.pyzbar import decode

from .processing import binarize, extract_and_warp_roi, rotate_image_horizontally

if TYPE_CHECKING:
    from .models import ImageContext


class Pipeline:
    def __init__(self, steps: list[Step]) -> None:
        self.steps = steps

    def run(self, ctx: ImageContext) -> ImageContext:
        for step in self.steps:
            step(ctx)
        return ctx


class Step(Protocol):
    def __call__(self, ctx: ImageContext) -> None: ...


class RotateStep:
    def __call__(self, ctx: ImageContext) -> None:
        ctx.current = rotate_image_horizontally(ctx.current)


class PreprocessOCRStep:
    def __call__(self, ctx: ImageContext) -> None:
        img = np.array(ctx.current)
        img = extract_and_warp_roi(img)
        img = binarize(img)
        ctx.current = Image.fromarray(img)


class BarcodeStep:
    def __call__(self, ctx: ImageContext) -> None:
        decoded = decode(ctx.current)
        if decoded:
            ctx.barcode = decoded[0].data.decode("utf-8")


class OrderExtractionStep:
    def __init__(self, psm_modes: list[int] | None = None) -> None:
        self.psm_modes = psm_modes or [6, 4]
        self.order_pattern = re.compile(r"\d{5,15}-\d{4}-\d")

    def __call__(self, ctx: ImageContext) -> None:
        if not ctx.meta.get("ocr_attempts"):
            ctx.meta["ocr_attempts"] = []

        for psm in self.psm_modes:
            text = self._extract(ctx.current, psm)
            match = self.order_pattern.search(text)
            ctx.meta["ocr_attempts"].append(
                {
                    "psm": psm,
                    "text": text,
                    "found_order": bool(match),
                }
            )
            if match:
                ctx.order = match.group(0)
                return

    @staticmethod
    def _extract(image: Image.Image, psm: int) -> str:
        osd = pytesseract.image_to_osd(image, output_type=pytesseract.Output.DICT)
        rotation = osd.get("rotate", 0)

        if rotation:
            image = image.rotate(-rotation, expand=True)

        return pytesseract.image_to_string(
            image,
            config=f"--psm {psm} -c tessedit_char_whitelist=0123456789-",
        )
