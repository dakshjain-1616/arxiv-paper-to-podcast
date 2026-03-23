"""Text-to-speech generation via ElevenLabs, with pydub audio assembly."""

import io
import logging
import os
import struct
import tempfile
import wave
from pathlib import Path

from pydub import AudioSegment

from .rewriter import parse_dialogue

logger = logging.getLogger(__name__)

_PAUSE_MS = int(os.getenv("TTS_PAUSE_MS", "400"))  # silence between turns


def generate_audio(
    dialogue: str,
    output_path: str,
    mock: bool = False,
) -> str:
    """Convert a podcast dialogue string to an MP3 file.

    Args:
        dialogue: raw dialogue text with ALEX:/SAM: prefixes
        output_path: destination path for the MP3 file
        mock: if True, generate silent placeholder audio without calling API

    Returns:
        Absolute path of the written MP3 file
    """
    turns = parse_dialogue(dialogue)
    if not turns:
        raise ValueError("No dialogue turns found — check your script format.")

    if mock or not os.getenv("ELEVENLABS_API_KEY"):
        logger.info("Using mock TTS (no ELEVENLABS_API_KEY set)")
        return _generate_mock_audio(turns, output_path)

    return _generate_elevenlabs_audio(turns, output_path)


def _generate_elevenlabs_audio(turns: list[tuple[str, str]], output_path: str) -> str:
    """Call ElevenLabs API to synthesise each dialogue turn then merge."""
    try:
        from elevenlabs import ElevenLabs
    except ImportError as exc:
        raise ImportError(
            "elevenlabs package is required. Install with: pip install elevenlabs"
        ) from exc

    client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
    model_id = os.getenv("ELEVENLABS_MODEL", "eleven_monolingual_v1")
    voice_alex = os.getenv("ELEVENLABS_VOICE_ALEX", "21m00Tcm4TlvDq8ikWAM")
    voice_sam = os.getenv("ELEVENLABS_VOICE_SAM", "AZnzlk1XvdvUeBnXmlld")

    segments: list[AudioSegment] = []
    silence = AudioSegment.silent(duration=_PAUSE_MS)

    for speaker, text in turns:
        voice_id = voice_alex if speaker == "ALEX" else voice_sam
        logger.debug("TTS: %s — %s…", speaker, text[:60])

        audio_bytes = client.generate(
            text=text,
            voice=voice_id,
            model=model_id,
        )
        segment = AudioSegment.from_file(io.BytesIO(audio_bytes), format="mp3")
        segments.append(segment)
        segments.append(silence)

    combined = _concat_segments(segments)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    combined.export(output_path, format="mp3")
    logger.info("Audio saved to %s (%.1f s)", output_path, combined.duration_seconds)
    return output_path


def _generate_mock_audio(turns: list[tuple[str, str]], output_path: str) -> str:
    """Generate a silent audio file as a placeholder when no API key is present.

    Uses stdlib ``wave`` to avoid any dependency on ffmpeg.
    """
    sample_rate = 8000
    num_samples = sample_rate * len(turns)  # 1 second per turn

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(output_path, "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(b"\x00" * num_samples * 2)

    logger.info(
        "Mock TTS: created silent audio file at %s for %d turns", output_path, len(turns)
    )
    return output_path


def _concat_segments(segments: list[AudioSegment]) -> AudioSegment:
    if not segments:
        return AudioSegment.silent(duration=1000)
    result = segments[0]
    for seg in segments[1:]:
        result = result + seg
    return result
