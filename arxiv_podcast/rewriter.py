"""Rewrites a research paper as an engaging podcast dialogue using Anthropic."""

import logging
import os
import re

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are a podcast script writer who specialises in making academic \
research accessible and engaging. You write lively, conversational two-host dialogue \
that any curious listener can follow without needing a PhD."""

_USER_TEMPLATE = """\
Create an engaging podcast script from the research paper below. \
The show has two hosts: ALEX (enthusiastic, big-picture thinker) and SAM \
(detail-oriented, loves to ask clarifying questions).

Paper title: {title}
Authors: {authors}
Published: {published}
Abstract: {abstract}

Key content extracted from the paper:
---
{text}
---

Requirements:
- Start with a short, punchy intro that hooks the listener
- Explain the core idea and why it matters in plain language
- Cover the main methodology and key results
- End with a forward-looking takeaway
- Target length: 750–1 050 words (about 5–7 minutes of audio)
- Format EVERY line as either "ALEX: ..." or "SAM: ..." — no stage directions, no labels

Write the complete script now."""


def rewrite_as_dialogue(
    paper_info: dict,
    text: str,
    mock: bool = False,
) -> str:
    """Rewrite paper content as a podcast dialogue.

    Args:
        paper_info: dict from fetcher.fetch_paper()
        text: extracted paper text from extractor.extract_text()
        mock: if True, return a canned script without calling the API

    Returns:
        Podcast dialogue as a plain string with ALEX:/SAM: prefixed lines
    """
    if mock or not os.getenv("ANTHROPIC_API_KEY"):
        logger.info("Using mock dialogue (no ANTHROPIC_API_KEY set)")
        return _mock_dialogue(paper_info)

    try:
        import anthropic
    except ImportError as exc:
        raise ImportError(
            "anthropic package is required. Install with: pip install anthropic"
        ) from exc

    model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
    max_tokens = int(os.getenv("ANTHROPIC_MAX_TOKENS", "2048"))

    authors_str = ", ".join(paper_info.get("authors", [])[:4])
    if len(paper_info.get("authors", [])) > 4:
        authors_str += f" et al. ({len(paper_info['authors'])} total)"

    user_prompt = _USER_TEMPLATE.format(
        title=paper_info.get("title", "Unknown Title"),
        authors=authors_str or "Unknown",
        published=paper_info.get("published", ""),
        abstract=paper_info.get("abstract", "")[:1500],
        text=text[:8000],
    )

    logger.info("Calling Anthropic API (model=%s, max_tokens=%d)", model, max_tokens)

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    message = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    dialogue = message.content[0].text.strip()
    logger.info("Generated dialogue: %d chars", len(dialogue))
    return dialogue


def parse_dialogue(dialogue: str) -> list[tuple[str, str]]:
    """Parse dialogue text into a list of (speaker, text) tuples.

    Args:
        dialogue: raw dialogue string with ALEX:/SAM: prefixed lines

    Returns:
        List of (speaker, text) where speaker is "ALEX" or "SAM"
    """
    turns = []
    for line in dialogue.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^(ALEX|SAM)\s*:\s*(.+)$", line, re.IGNORECASE)
        if m:
            speaker = m.group(1).upper()
            text = m.group(2).strip()
            if text:
                turns.append((speaker, text))
    return turns


def _mock_dialogue(paper_info: dict) -> str:
    title = paper_info.get("title", "this fascinating paper")
    authors = paper_info.get("authors", ["the researchers"])
    first_author = authors[0] if authors else "the authors"

    return f"""ALEX: Welcome back to Paper Pod, the show where we crack open the latest \
research so you don't have to. I'm Alex, and with me as always is Sam.
SAM: Hey everyone! Today we're diving into a paper called "{title}".
ALEX: I have to say, when I first read the abstract on this one I thought — okay, \
this could genuinely change how people think about this problem.
SAM: Let's set the scene. {first_author} and colleagues published this work and the \
central question they're asking is: can we do better than the existing approaches?
ALEX: And spoiler — the answer seems to be yes, at least under the conditions they tested.
SAM: Right. So the key insight here is that instead of treating this as one monolithic \
problem, they break it into smaller, more tractable sub-problems.
ALEX: Which is elegant. I love when a paper's whole contribution is basically \
"here's the framing you've been missing."
SAM: The methodology is solid too. They run controlled experiments across multiple \
benchmarks and the gains are consistent, which always makes me more confident in the results.
ALEX: What I found most compelling was the ablation study. They really do isolate each \
component to show what's doing the heavy lifting.
SAM: For listeners not in the field — an ablation study is where you remove parts of \
your system one at a time to see what actually matters. It's like pulling fuses to find \
the one that controls the air conditioning.
ALEX: Perfect analogy. And the results suggest that the novel component accounts for \
the majority of the improvement.
SAM: There are open questions though. The evaluation is mostly on standard benchmarks, \
and it would be great to see real-world deployment results.
ALEX: Totally fair. That's the gap between a great paper and a production system.
SAM: But as a research contribution this is genuinely exciting. It opens up a new \
direction that I think we'll see a lot of follow-up work on.
ALEX: Agreed. If you want to read the full paper just search for it on arXiv. \
We'll link it in the show notes.
SAM: Thanks for listening everyone — and remember, the best way to understand the \
future is to read about it today.
ALEX: See you next episode!"""
