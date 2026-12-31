import re
import fitz
from config import MAX_MB

class PDFError(ValueError):
    pass

def clean(text):
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    return re.sub(r"\s+", " ", text).strip()

def extract(name, data):
    if not name.lower().endswith(".pdf") or not data.startswith(b"%PDF"):
        raise PDFError(f"{name} is not a valid PDF.")
    if len(data) > MAX_MB * 1024 * 1024:
        raise PDFError(f"{name} is larger than {MAX_MB} MB.")
    try:
        with fitz.open(stream=data, filetype="pdf") as doc:
            if doc.needs_pass:
                raise PDFError(f"{name} is password protected.")
            pages = [(i, clean(p.get_text())) for i, p in enumerate(doc, 1)]
    except PDFError:
        raise
    except Exception as e:
        raise PDFError(f"{name} could not be read; it may be corrupted.") from e
    pages = [(i, t) for i, t in pages if t]
    if not pages:
        raise PDFError(f"{name} has no selectable text. It looks scanned; run OCR first.")
    return pages
