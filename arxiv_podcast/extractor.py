"""Extracts and cleans text from a PDF file."""

import logging
import os
import re

logger = logging.getLogger(__name__)

MAX_CHARS = int(os.getenv("MAX_PDF_CHARS", "15000"))


def extract_text(pdf_path: str, max_chars: int = MAX_CHARS) -> str:
    """Extract text from a PDF file using PyMuPDF.

    Args:
        pdf_path: absolute path to the PDF file
        max_chars: maximum characters to return (controls LLM cost)

    Returns:
        Cleaned extracted text, truncated to max_chars
    """
    try:
        import fitz  # PyMuPDF
    except ImportError as exc:
        raise ImportError(
            "PyMuPDF is required for PDF extraction. "
            "Install it with: pip install pymupdf"
        ) from exc

    logger.info("Extracting text from %s (max %d chars)", pdf_path, max_chars)

    doc = fitz.open(pdf_path)
    pages_text = []

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text("text")
        pages_text.append(text)
        # Stop early if we have enough text
        if sum(len(t) for t in pages_text) > max_chars:
            break

    doc.close()

    raw = "\n".join(pages_text)
    cleaned = _clean_text(raw)
    truncated = cleaned[:max_chars]

    logger.info(
        "Extracted %d chars from %d pages", len(truncated), len(pages_text)
    )
    return truncated


def _clean_text(text: str) -> str:
    """Remove common PDF artefacts: headers, footers, ligature issues, etc."""
    # Remove lines that are just page numbers or arXiv headers
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        stripped = line.strip()
        # Skip blank lines only if we already have content
        if not stripped:
            if cleaned:
                cleaned.append("")
            continue
        # Skip lone page numbers
        if re.fullmatch(r"\d{1,3}", stripped):
            continue
        # Skip arXiv submission lines
        if re.match(r"arXiv:\d{4}\.\d+", stripped):
            continue
        cleaned.append(stripped)

    joined = "\n".join(cleaned)
    # Collapse multiple blank lines
    joined = re.sub(r"\n{3,}", "\n\n", joined)
    # Fix hyphenated line-breaks
    joined = re.sub(r"-\n([a-z])", r"\1", joined)
    return joined.strip()
