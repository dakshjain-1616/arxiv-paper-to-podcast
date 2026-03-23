"""Orchestrates the full arXiv → podcast pipeline."""

import logging
import os
from pathlib import Path

from .fetcher import fetch_paper
from .extractor import extract_text
from .rewriter import rewrite_as_dialogue
from .tts import generate_audio

logger = logging.getLogger(__name__)


def convert_paper_to_podcast(
    arxiv_id: str,
    output_path: str | None = None,
    output_dir: str | None = None,
    mock: bool = False,
) -> dict:
    """Convert an arXiv paper to a podcast MP3.

    Args:
        arxiv_id: arXiv paper identifier, e.g. "2401.12345"
        output_path: explicit path for the output MP3 (overrides output_dir)
        output_dir: directory for downloads and output; defaults to OUTPUT_DIR env var
        mock: skip real API calls and use built-in mocks (useful for testing/demos)

    Returns:
        dict with keys: arxiv_id, title, authors, pdf_path, dialogue, audio_path
    """

    # Resolve output directory
    save_dir = output_dir or os.getenv("OUTPUT_DIR", "./output")
    Path(save_dir).mkdir(parents=True, exist_ok=True)

    if output_path is None:
        safe_id = arxiv_id.replace("/", "_").replace(".", "_")
        output_path = os.path.join(save_dir, f"{safe_id}_podcast.mp3")

    # ── Step 1: Fetch metadata + PDF ─────────────────────────────────────────
    logger.info("[1/4] Fetching paper %s", arxiv_id)
    if mock:
        paper = _mock_paper_info(arxiv_id)
    else:
        paper = fetch_paper(arxiv_id, output_dir=save_dir)

    # ── Step 2: Extract text from PDF ────────────────────────────────────────
    logger.info("[2/4] Extracting text from PDF")
    if mock or not os.path.exists(paper.get("pdf_path", "")):
        text = _mock_extracted_text()
    else:
        text = extract_text(paper["pdf_path"])

    # ── Step 3: Rewrite as dialogue ──────────────────────────────────────────
    logger.info("[3/4] Generating podcast dialogue")
    dialogue = rewrite_as_dialogue(paper, text, mock=mock)

    # ── Step 4: TTS audio generation ─────────────────────────────────────────
    logger.info("[4/4] Synthesising audio")
    audio_path = generate_audio(dialogue, output_path, mock=mock)

    result = {
        "arxiv_id": arxiv_id,
        "title": paper.get("title", ""),
        "authors": paper.get("authors", []),
        "pdf_path": paper.get("pdf_path", ""),
        "dialogue": dialogue,
        "audio_path": audio_path,
    }

    logger.info("Done! Podcast at: %s", audio_path)
    return result


# ── Mock helpers ──────────────────────────────────────────────────────────────

def _mock_paper_info(arxiv_id: str) -> dict:
    return {
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"],
        "abstract": (
            "The dominant sequence transduction models are based on complex recurrent or "
            "convolutional neural networks that include an encoder and a decoder. The best "
            "performing models also connect the encoder and decoder through an attention "
            "mechanism. We propose a new simple network architecture, the Transformer, "
            "based solely on attention mechanisms, dispensing with recurrence and "
            "convolutions entirely."
        ),
        "pdf_path": "",
        "arxiv_id": arxiv_id,
        "url": f"https://arxiv.org/abs/{arxiv_id}",
        "published": "2017-06-12",
        "categories": ["cs.CL", "cs.LG"],
    }


def _mock_extracted_text() -> str:
    return (
        "We propose the Transformer, a model architecture eschewing recurrence and instead "
        "relying entirely on an attention mechanism to draw global dependencies between input "
        "and output. The Transformer allows for significantly more parallelization and can "
        "reach a new state of the art in translation quality after being trained for as little "
        "as twelve hours on eight P100 GPUs.\n\n"
        "Multi-head attention allows the model to jointly attend to information from different "
        "representation subspaces at different positions. With a single attention head, "
        "averaging inhibits this.\n\n"
        "On the WMT 2014 English-to-German translation task, the big transformer model "
        "outperforms the best previously reported models including ensembles by more than "
        "2.0 BLEU, establishing a new state-of-the-art BLEU score of 28.4."
    )
