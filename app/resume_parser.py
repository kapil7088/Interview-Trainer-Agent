"""
Resume parsing utilities — extracts clean text from PDF uploads.
"""

import os
import re
import logging
from typing import Optional

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_pdf(filepath: str) -> str:
    """
    Try pdfplumber first (better layout), fall back to PyPDF2.
    Returns extracted plain text, cleaned of excess whitespace.
    """
    text = ""

    # --- pdfplumber (preferred) ---
    try:
        import pdfplumber
        with pdfplumber.open(filepath) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
            text = "\n".join(pages)
        if text.strip():
            return _clean_text(text)
    except Exception as exc:
        logger.warning("pdfplumber failed, trying PyPDF2: %s", exc)

    # --- PyPDF2 fallback ---
    try:
        import PyPDF2
        with open(filepath, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() or ""
        return _clean_text(text)
    except Exception as exc:
        logger.error("PDF extraction failed completely: %s", exc)
        return ""


def _clean_text(text: str) -> str:
    """Remove excessive whitespace while preserving structure."""
    # Collapse 3+ newlines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Collapse multiple spaces
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def sanitize_filename(filename: str) -> str:
    """Return a safe filename for storage."""
    name = os.path.splitext(filename)[0]
    name = re.sub(r"[^\w\-]", "_", name)
    ext = os.path.splitext(filename)[1].lower()
    return f"{name[:50]}{ext}"
