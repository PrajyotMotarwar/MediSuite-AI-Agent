from __future__ import annotations

from pathlib import Path

import pytesseract
from pdf2image import convert_from_path
from PIL import Image

from medisuite.config import settings


class OCRService:
    def __init__(self) -> None:
        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    def extract_text(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            images = convert_from_path(
                path,
                poppler_path=settings.poppler_path or None,
            )
            return "\n".join(pytesseract.image_to_string(image) for image in images)
        if suffix in {".png", ".jpg", ".jpeg", ".webp", ".tiff", ".bmp"}:
            with Image.open(path) as image:
                return pytesseract.image_to_string(image)
        if suffix in {".txt", ".csv"}:
            return path.read_text(encoding="utf-8", errors="ignore")
        raise ValueError(f"Unsupported document type: {suffix}")
