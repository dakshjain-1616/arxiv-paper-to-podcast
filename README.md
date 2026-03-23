[![Try NEO in VS Code](https://img.shields.io/badge/VS%20Code-Try%20NEO-007ACC?style=for-the-badge&logo=visualstudiocode&logoColor=white)](https://marketplace.visualstudio.com/items?itemName=NeoResearchInc.heyneo)
# ArXiv Paper to Podcast Converter

> Built autonomously using [NEO](https://heyneo.so) — your autonomous AI Agent

Turn any arXiv research paper into an engaging podcast episode — automatically.

The pipeline fetches the paper, extracts the key ideas, rewrites the content as a two-host conversational dialogue using an LLM, then synthesises the audio with text-to-speech. The result is a ready-to-listen MP3 that makes cutting-edge research accessible to commuters, students, and curious minds.

## How it works

```
arXiv ID → PDF download → text extraction (PyMuPDF)
         → LLM rewrite as dialogue (Anthropic Claude)
         → TTS synthesis per speaker (ElevenLabs)
         → merged MP3 (pydub)
```

## Quick start

```bash
# 1. Clone the repo
git clone https://github.com/NeoResearchAI/arxiv-podcast
cd arxiv-podcast

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and add your API keys (or leave blank for mock/demo mode)

# 4. Run the demo (works with zero API keys in mock mode)
python demo.py

# 5. Convert a real paper (requires API keys)
python demo.py 2401.12345
# or via the installed CLI:
pip install -e .
arxiv-podcast 2401.12345
```

## CLI usage

```
arxiv-podcast <arxiv_id> [options]

Arguments:
  arxiv_id             arXiv paper ID, e.g. 2401.12345 or 1706.03762

Options:
  -o, --output PATH    Output MP3 file path
  --output-dir DIR     Directory for downloads and output
  --mock               Force mock mode (no API calls, silent audio)
  --dialogue-only      Print script to stdout without generating audio
  --log-level LEVEL    DEBUG | INFO | WARNING | ERROR (default: INFO)
```

### Examples

```bash
# Convert the "Attention is All You Need" paper
arxiv-podcast 1706.03762

# Save to a custom path
arxiv-podcast 2401.12345 -o ~/podcasts/paper.mp3

# Print the dialogue script only
arxiv-podcast 1706.03762 --dialogue-only

# Dry-run with no API calls
arxiv-podcast 1706.03762 --mock
```

## Environment variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | Yes (live mode) | — | Anthropic API key for dialogue generation |
| `ANTHROPIC_MODEL` | No | `claude-sonnet-4-6` | Claude model ID |
| `ANTHROPIC_MAX_TOKENS` | No | `2048` | Max tokens for LLM response |
| `ELEVENLABS_API_KEY` | Yes (live mode) | — | ElevenLabs API key for TTS |
| `ELEVENLABS_MODEL` | No | `eleven_monolingual_v1` | ElevenLabs TTS model |
| `ELEVENLABS_VOICE_ALEX` | No | `21m00Tcm4TlvDq8ikWAM` | Voice ID for host Alex |
| `ELEVENLABS_VOICE_SAM` | No | `AZnzlk1XvdvUeBnXmlld` | Voice ID for host Sam |
| `OUTPUT_DIR` | No | `./output` | Output directory for PDFs and MP3s |
| `MAX_PDF_CHARS` | No | `15000` | Max characters extracted from PDF |
| `TTS_PAUSE_MS` | No | `400` | Silence between speaker turns (ms) |
| `LOG_LEVEL` | No | `INFO` | Logging verbosity |
| `ARXIV_DELAY_SECONDS` | No | `1.0` | Delay between arXiv API requests |
| `ARXIV_RETRIES` | No | `3` | Number of arXiv fetch retries |

## Running tests

```bash
pip install -r requirements.txt
python -m pytest tests/ -v
```

Tests cover PDF extraction, LLM rewriting, TTS generation, and the full pipeline. All tests run without API keys using mocks.

## Project structure

```
arxiv_podcast/
├── __init__.py       — package entry point
├── fetcher.py        — arXiv metadata + PDF download
├── extractor.py      — PDF text extraction (PyMuPDF)
├── rewriter.py       — LLM dialogue generation (Anthropic)
├── tts.py            — TTS audio synthesis (ElevenLabs + pydub)
├── pipeline.py       — orchestrates all four steps
└── cli.py            — command-line interface

tests/
├── conftest.py       — shared fixtures
├── test_fetcher.py
├── test_extractor.py
├── test_rewriter.py
├── test_tts.py
└── test_pipeline.py

demo.py               — zero-key runnable demo
requirements.txt      — pinned dependencies
.env.example          — environment variable template
```

## Tech stack

- **[arxiv](https://pypi.org/project/arxiv/)** — arXiv paper search and PDF download
- **[anthropic](https://pypi.org/project/anthropic/)** — Claude LLM for dialogue generation
- **[elevenlabs](https://pypi.org/project/elevenlabs/)** — neural text-to-speech
- **[pydub](https://pypi.org/project/pydub/)** — audio assembly and MP3 export
- **[PyMuPDF](https://pypi.org/project/pymupdf/)** — fast, accurate PDF text extraction

---

*Built autonomously using [NEO](https://heyneo.so) - your autonomous AI Agent https://heyneo.so*
