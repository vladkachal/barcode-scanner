from __future__ import annotations

import asyncio

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from PIL import Image

from .models import ImageContext, RecognitionResult
from .pipelines import (
    BarcodeStep,
    OrderExtractionStep,
    Pipeline,
    PreprocessOCRStep,
    RotateStep,
)


def process_image(path: Path) -> RecognitionResult:
    image = Image.open(path)
    ctx = ImageContext(
        original=image,
        current=image,
    )
    pipeline = Pipeline(
        [
            RotateStep(),
            BarcodeStep(),
            PreprocessOCRStep(),
            OrderExtractionStep(),
        ]
    )
    pipeline.run(ctx)

    return RecognitionResult(
        barcode=ctx.barcode,
        order=ctx.order,
    )


async def process_image_async(path: Path) -> RecognitionResult:
    return await asyncio.to_thread(process_image, path)
