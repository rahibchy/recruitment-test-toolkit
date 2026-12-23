"""Pages of a finished PDF as pictures."""

from __future__ import annotations

import io
import threading
from functools import lru_cache

import pypdfium2

_lock = threading.Lock()  # PDFium can't be used from two threads at once


@lru_cache(maxsize=64)
def page_count(pdf: bytes) -> int:
    with _lock:
        document = pypdfium2.PdfDocument(pdf)
        try:
            return len(document)
        finally:
            document.close()


@lru_cache(maxsize=64)
def page_picture(pdf: bytes, number: int, width: int = 1400) -> bytes:
    """Page `number`, counted from 1, as a PNG `width` pixels wide."""
    with _lock:
        document = pypdfium2.PdfDocument(pdf)
        try:
            page = document[number - 1]
            picture = page.render(scale=width / page.get_width()).to_pil().convert("RGB")
        finally:
            document.close()
    out = io.BytesIO()
    picture.save(out, "PNG")
    return out.getvalue()
