"""Tests for arxiv_podcast.tts — audio generation"""

import os
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch


class TestGenerateAudio:
    def test_mock_creates_file(self, sample_dialogue, tmp_path):
        from arxiv_podcast.tts import generate_audio
        output = str(tmp_path / "test_podcast.mp3")
        result = generate_audio(sample_dialogue, output, mock=True)
        assert os.path.exists(result)

    def test_mock_returns_output_path(self, sample_dialogue, tmp_path):
        from arxiv_podcast.tts import generate_audio
        output = str(tmp_path / "output.mp3")
        result = generate_audio(sample_dialogue, output, mock=True)
        assert result == output

    def test_mock_creates_valid_mp3(self, sample_dialogue, tmp_path):
        """Generated file should be a non-empty MP3."""
        from arxiv_podcast.tts import generate_audio
        output = str(tmp_path / "out.mp3")
        generate_audio(sample_dialogue, output, mock=True)
        assert Path(output).stat().st_size > 0

    def test_auto_mock_without_api_key(self, sample_dialogue, tmp_path):
        """Should auto-switch to mock when no ELEVENLABS_API_KEY set."""
        from arxiv_podcast.tts import generate_audio
        output = str(tmp_path / "auto_mock.mp3")
        result = generate_audio(sample_dialogue, output)
        assert os.path.exists(result)

    def test_creates_output_directory(self, sample_dialogue, tmp_path):
        """generate_audio should create parent directories if needed."""
        nested = str(tmp_path / "deep" / "dir" / "podcast.mp3")
        from arxiv_podcast.tts import generate_audio
        generate_audio(sample_dialogue, nested, mock=True)
        assert os.path.exists(nested)

    def test_raises_for_empty_dialogue(self, tmp_path):
        from arxiv_podcast.tts import generate_audio
        with pytest.raises(ValueError, match="No dialogue turns"):
            generate_audio("No speaker prefixes here.", str(tmp_path / "x.mp3"), mock=True)

    def test_calls_elevenlabs_when_key_set(self, sample_dialogue, tmp_path, monkeypatch):
        monkeypatch.setenv("ELEVENLABS_API_KEY", "el-test-key")

        fake_audio_bytes = b"ID3" + b"\x00" * 100  # minimal fake MP3 bytes

        with patch("elevenlabs.ElevenLabs", create=True) as MockEL:
            mock_el_client = MagicMock()
            MockEL.return_value = mock_el_client
            # client.generate() returns bytes directly
            mock_el_client.generate.return_value = fake_audio_bytes

            # Mock pydub to avoid needing a real MP3 decoder
            with patch("arxiv_podcast.tts.AudioSegment") as MockAudioSegment:
                mock_seg = MagicMock()
                mock_seg.__add__ = lambda s, o: s
                mock_seg.duration_seconds = 5.0
                MockAudioSegment.from_file.return_value = mock_seg
                MockAudioSegment.silent.return_value = mock_seg
                mock_seg.export = MagicMock()

                output = str(tmp_path / "real.mp3")
                from arxiv_podcast import tts
                tts.generate_audio(sample_dialogue, output)

        mock_el_client.generate.assert_called()


class TestMockAudio:
    def test_silence_duration_scales_with_dialogue(self, tmp_path):
        """Longer dialogue should produce longer silence in mock mode."""
        from arxiv_podcast.tts import generate_audio
        short = "ALEX: Hi.\nSAM: Hi."
        long_d = ("ALEX: " + "word " * 200 + "\n") * 5

        short_out = str(tmp_path / "short.mp3")
        long_out = str(tmp_path / "long.mp3")

        generate_audio(short, short_out, mock=True)
        generate_audio(long_d, long_out, mock=True)

        short_size = Path(short_out).stat().st_size
        long_size = Path(long_out).stat().st_size
        assert long_size > short_size
