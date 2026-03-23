"""Fetches arXiv paper metadata and downloads the PDF."""

import os
import logging
import tempfile
from pathlib import Path

import arxiv

logger = logging.getLogger(__name__)


def fetch_paper(arxiv_id: str, output_dir: str | None = None) -> dict:
    """Fetch paper metadata and download PDF from arXiv.

    Args:
        arxiv_id: arXiv paper ID, e.g. "2401.12345" or "2401.12345v2"
        output_dir: directory to save the PDF; defaults to system temp dir

    Returns:
        dict with keys: title, authors, abstract, pdf_path, arxiv_id, url
    """
    clean_id = arxiv_id.strip().lstrip("arxiv:").lstrip("arXiv:")
    logger.info("Fetching arXiv paper: %s", clean_id)

    client = arxiv.Client(
        page_size=1,
        delay_seconds=float(os.getenv("ARXIV_DELAY_SECONDS", "1.0")),
        num_retries=int(os.getenv("ARXIV_RETRIES", "3")),
    )
    search = arxiv.Search(id_list=[clean_id])
    results = list(client.results(search))

    if not results:
        raise ValueError(f"No paper found for arXiv ID: {clean_id}")

    paper = results[0]

    save_dir = output_dir or os.getenv("OUTPUT_DIR", tempfile.gettempdir())
    Path(save_dir).mkdir(parents=True, exist_ok=True)
    pdf_path = os.path.join(save_dir, f"{clean_id.replace('/', '_')}.pdf")

    if not os.path.exists(pdf_path):
        logger.info("Downloading PDF to %s", pdf_path)
        paper.download_pdf(filename=pdf_path)
    else:
        logger.info("PDF already cached at %s", pdf_path)

    info = {
        "title": paper.title,
        "authors": [a.name for a in paper.authors],
        "abstract": paper.summary.replace("\n", " ").strip(),
        "pdf_path": pdf_path,
        "arxiv_id": clean_id,
        "url": paper.entry_id,
        "published": str(paper.published.date()) if paper.published else "",
        "categories": paper.categories,
    }

    logger.info("Fetched: %s (%d authors)", info["title"], len(info["authors"]))
    return info
