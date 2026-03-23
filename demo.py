#!/usr/bin/env python3
"""
demo.py — ArXiv Paper to Podcast Converter demo

Works without any API keys by using built-in mock mode.
Set ANTHROPIC_API_KEY + ELEVENLABS_API_KEY in .env to use real APIs.

Usage:
    python demo.py
    python demo.py 1706.03762      # specify an arXiv ID
"""

import os
import sys
import logging
from pathlib import Path

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO")),
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("demo")


def detect_mock_mode() -> tuple[bool, list[str]]:
    """Return (is_mock, missing_keys)."""
    missing = []
    if not os.getenv("ANTHROPIC_API_KEY"):
        missing.append("ANTHROPIC_API_KEY")
    if not os.getenv("ELEVENLABS_API_KEY"):
        missing.append("ELEVENLABS_API_KEY")
    return bool(missing), missing


def print_banner():
    print("=" * 60)
    print("  ArXiv Paper → Podcast Converter")
    print("  github.com/NeoResearchAI — built autonomously by NEO")
    print("=" * 60)


def print_result(result: dict, mock: bool):
    print("\n" + "─" * 60)
    print(f"  Title    : {result['title']}")
    if result.get("authors"):
        authors_str = ", ".join(result["authors"][:3])
        if len(result["authors"]) > 3:
            authors_str += f" +{len(result['authors']) - 3} more"
        print(f"  Authors  : {authors_str}")
    print(f"  arXiv ID : {result['arxiv_id']}")
    print(f"  Audio    : {result['audio_path']}")
    if mock:
        print("\n  [MOCK MODE] Audio is silent placeholder — no API calls made.")
        print("  Set ANTHROPIC_API_KEY + ELEVENLABS_API_KEY for real output.")
    print("─" * 60)

    print("\n── Dialogue preview (first 600 chars) ──\n")
    preview = result["dialogue"][:600]
    if len(result["dialogue"]) > 600:
        preview += "\n  [... truncated ...]"
    print(preview)
    print()


def main():
    print_banner()

    arxiv_id = sys.argv[1] if len(sys.argv) > 1 else os.getenv("DEMO_ARXIV_ID", "1706.03762")

    is_mock, missing = detect_mock_mode()
    if is_mock:
        print(f"\nMissing API keys: {', '.join(missing)}")
        print("Running in MOCK MODE (no real API calls).\n")
    else:
        print(f"\nAll API keys detected — running in LIVE MODE.\n")

    print(f"Converting paper: {arxiv_id}")
    output_dir = os.getenv("OUTPUT_DIR", "./output")

    from arxiv_podcast.pipeline import convert_paper_to_podcast

    result = convert_paper_to_podcast(
        arxiv_id=arxiv_id,
        output_dir=output_dir,
        mock=is_mock,
    )

    print_result(result, mock=is_mock)
    print("Demo complete.")


if __name__ == "__main__":
    main()
