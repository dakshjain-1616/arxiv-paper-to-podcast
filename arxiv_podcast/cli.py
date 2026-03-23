"""Command-line interface for arxiv-podcast."""

import argparse
import logging
import os
import sys


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="arxiv-podcast",
        description="Convert an arXiv paper into a podcast-style audio episode.",
    )
    parser.add_argument(
        "arxiv_id",
        help="arXiv paper ID, e.g. 2401.12345 or 1706.03762",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output MP3 file path (default: <id>_podcast.mp3 in OUTPUT_DIR)",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory for downloads and output (default: ./output or OUTPUT_DIR env)",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Run in mock mode — no API calls, generates silent placeholder audio",
    )
    parser.add_argument(
        "--dialogue-only",
        action="store_true",
        help="Print the generated dialogue script and exit without generating audio",
    )
    parser.add_argument(
        "--log-level",
        default=os.getenv("LOG_LEVEL", "INFO"),
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO)",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    from arxiv_podcast.pipeline import convert_paper_to_podcast

    # Auto-enable mock if no API keys
    mock = args.mock
    if not mock and not os.getenv("ANTHROPIC_API_KEY"):
        print(
            "Warning: ANTHROPIC_API_KEY not set — running in mock mode.",
            file=sys.stderr,
        )
        mock = True

    try:
        result = convert_paper_to_podcast(
            arxiv_id=args.arxiv_id,
            output_path=args.output,
            output_dir=args.output_dir,
            mock=mock,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.dialogue_only:
        print(result["dialogue"])
        return

    print(f"\nPaper : {result['title']}")
    print(f"Audio : {result['audio_path']}")


if __name__ == "__main__":
    main()
