"""Shared fixtures for arxiv-podcast tests."""

import os
import io
import tempfile
import pytest


# ── Ensure no real API keys leak in tests ─────────────────────────────────────
@pytest.fixture(autouse=True)
def no_real_api_keys(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)


@pytest.fixture()
def tmp_dir(tmp_path):
    return str(tmp_path)


@pytest.fixture()
def sample_paper_info():
    return {
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit"],
        "abstract": (
            "We propose the Transformer, a model architecture relying entirely on "
            "attention mechanisms. It achieves new state-of-the-art results in "
            "machine translation."
        ),
        "pdf_path": "",
        "arxiv_id": "1706.03762",
        "url": "https://arxiv.org/abs/1706.03762",
        "published": "2017-06-12",
        "categories": ["cs.CL", "cs.LG"],
    }


@pytest.fixture()
def sample_dialogue():
    return """ALEX: Welcome to Paper Pod! Today we're looking at the Transformer paper.
SAM: This is a foundational paper for modern NLP. Let's dig in.
ALEX: The core idea is replacing recurrence with pure attention mechanisms.
SAM: Right — multi-head attention lets the model attend to different positions simultaneously.
ALEX: And the results speak for themselves: 28.4 BLEU on English-to-German translation.
SAM: That was state of the art when it came out. It's hard to overstate the impact.
ALEX: Absolutely. Thanks for listening, everyone!
SAM: See you next time!"""


@pytest.fixture()
def minimal_pdf(tmp_path):
    """Create a minimal real PDF file using only stdlib (no extra deps at fixture level)."""
    # Minimal valid PDF with one page containing "Hello world" text
    pdf_content = b"""%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792]
/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj
4 0 obj << /Length 44 >>
stream
BT /F1 12 Tf 100 700 Td (Hello World PDF Test) Tj ET
endstream
endobj
5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj
xref
0 6
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000274 00000 n
0000000370 00000 n
trailer << /Size 6 /Root 1 0 R >>
startxref
441
%%EOF"""
    pdf_path = tmp_path / "test_paper.pdf"
    pdf_path.write_bytes(pdf_content)
    return str(pdf_path)
