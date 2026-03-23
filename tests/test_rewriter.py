"""Tests for arxiv_podcast.rewriter"""

import os
import pytest
from unittest.mock import MagicMock, patch


SAMPLE_TEXT = (
    "We propose the Transformer, a model architecture based solely on attention. "
    "Our model achieves 28.4 BLEU on English-to-German translation."
)


class TestRewriteAsDialogue:
    def test_mock_returns_string(self, sample_paper_info):
        from arxiv_podcast.rewriter import rewrite_as_dialogue
        result = rewrite_as_dialogue(sample_paper_info, SAMPLE_TEXT, mock=True)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_mock_contains_alex_and_sam(self, sample_paper_info):
        from arxiv_podcast.rewriter import rewrite_as_dialogue
        result = rewrite_as_dialogue(sample_paper_info, SAMPLE_TEXT, mock=True)
        assert "ALEX:" in result
        assert "SAM:" in result

    def test_mock_includes_paper_title(self, sample_paper_info):
        from arxiv_podcast.rewriter import rewrite_as_dialogue
        result = rewrite_as_dialogue(sample_paper_info, SAMPLE_TEXT, mock=True)
        # Title or a meaningful word from it should appear
        assert "Attention" in result or "Transformer" in result

    def test_auto_mock_when_no_api_key(self, sample_paper_info):
        """Should fall back to mock when ANTHROPIC_API_KEY is absent."""
        from arxiv_podcast.rewriter import rewrite_as_dialogue
        # No API key set (autouse fixture already cleared it)
        result = rewrite_as_dialogue(sample_paper_info, SAMPLE_TEXT)
        assert "ALEX:" in result

    def test_calls_anthropic_when_key_set(self, sample_paper_info, monkeypatch):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-key")

        mock_message = MagicMock()
        mock_message.content = [MagicMock(text="ALEX: Hello.\nSAM: Hi there.")]

        with patch("anthropic.Anthropic") as MockAnthropic:
            mock_client = MagicMock()
            MockAnthropic.return_value = mock_client
            mock_client.messages.create.return_value = mock_message

            from arxiv_podcast.rewriter import rewrite_as_dialogue
            result = rewrite_as_dialogue(sample_paper_info, SAMPLE_TEXT)

        mock_client.messages.create.assert_called_once()
        assert "ALEX: Hello." in result

    def test_anthropic_uses_env_model(self, sample_paper_info, monkeypatch):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")

        mock_message = MagicMock()
        mock_message.content = [MagicMock(text="ALEX: Test.\nSAM: Test.")]

        with patch("anthropic.Anthropic") as MockAnthropic:
            mock_client = MagicMock()
            MockAnthropic.return_value = mock_client
            mock_client.messages.create.return_value = mock_message

            from arxiv_podcast.rewriter import rewrite_as_dialogue
            rewrite_as_dialogue(sample_paper_info, SAMPLE_TEXT)

        call_kwargs = mock_client.messages.create.call_args
        assert call_kwargs.kwargs.get("model") == "claude-haiku-4-5-20251001"


class TestParseDialogue:
    def test_basic_parsing(self, sample_dialogue):
        from arxiv_podcast.rewriter import parse_dialogue
        turns = parse_dialogue(sample_dialogue)
        assert len(turns) > 0

    def test_returns_tuples(self, sample_dialogue):
        from arxiv_podcast.rewriter import parse_dialogue
        turns = parse_dialogue(sample_dialogue)
        for speaker, text in turns:
            assert speaker in ("ALEX", "SAM")
            assert isinstance(text, str)
            assert len(text) > 0

    def test_speaker_order_preserved(self, sample_dialogue):
        from arxiv_podcast.rewriter import parse_dialogue
        turns = parse_dialogue(sample_dialogue)
        speakers = [t[0] for t in turns]
        assert speakers[0] == "ALEX"
        assert speakers[1] == "SAM"

    def test_skips_blank_lines(self):
        from arxiv_podcast.rewriter import parse_dialogue
        text = "ALEX: Hello.\n\n\nSAM: Hi."
        turns = parse_dialogue(text)
        assert len(turns) == 2

    def test_skips_non_speaker_lines(self):
        from arxiv_podcast.rewriter import parse_dialogue
        text = "ALEX: Hello.\n[some stage direction]\nSAM: Hi."
        turns = parse_dialogue(text)
        assert len(turns) == 2

    def test_case_insensitive_speaker_matching(self):
        from arxiv_podcast.rewriter import parse_dialogue
        text = "alex: Hello.\nSam: Hi there."
        turns = parse_dialogue(text)
        assert len(turns) == 2
        assert turns[0][0] == "ALEX"
        assert turns[1][0] == "SAM"

    def test_empty_string_returns_empty_list(self):
        from arxiv_podcast.rewriter import parse_dialogue
        assert parse_dialogue("") == []
