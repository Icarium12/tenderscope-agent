"""Read PDFs, including scanned ones that contain only page images."""
import io

import numpy as np
import pypdfium2
from pypdf import PdfReader
from rapidocr import LangRec, ModelType, OCRVersion, RapidOCR

MAX_PAGES = 10


def embedded_text(pdf: bytes) -> str:
    pages = PdfReader(io.BytesIO(pdf)).pages
    return "\n".join(page.extract_text() or "" for page in pages)


def scanned_text(pdf: bytes) -> str:
    """Recognise the text on page images. Runs locally, so it uses no API quota."""
    engine = RapidOCR(params={
        "Global.log_level": "error",
        "Rec.lang_type": LangRec.LATIN,  # covers French accents
        "Rec.ocr_version": OCRVersion.PPOCRV5,
        "Rec.model_type": ModelType.MOBILE,
    })
    document = pypdfium2.PdfDocument(pdf)
    lines = []
    for number in range(min(len(document), MAX_PAGES)):
        image = document[number].render(scale=150 / 72).to_pil().convert("RGB")
        lines += engine(np.array(image)).txts or []
    if len(document) > MAX_PAGES:
        print(f"  read the first {MAX_PAGES} of {len(document)} pages")
    return "\n".join(lines)


def read_pdf(pdf: bytes) -> str:
    text = embedded_text(pdf)
    if len(text.strip()) < 200:
        text = scanned_text(pdf)
    if not text.strip():
        raise ValueError("No text found in the PDF")
    return text
