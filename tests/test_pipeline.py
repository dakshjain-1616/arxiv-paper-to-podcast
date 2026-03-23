"""Integration-level tests for arxiv_podcast.pipeline"""

import os
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch


class TestConvertPaperToPodcast:
    def test_mock_pipeline_returns_dict(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "1706.03762", output_dir=str(tmp_path), mock=True
        )
        assert isinstance(result, dict)

    def test_mock_pipeline_expected_keys(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "1706.03762", output_dir=str(tmp_path), mock=True
        )
        for key in ("arxiv_id", "title", "authors", "dialogue", "audio_path"):
            assert key in result, f"Missing key: {key}"

    def test_mock_creates_audio_file(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "1706.03762", output_dir=str(tmp_path), mock=True
        )
        assert Path(result["audio_path"]).exists()

    def test_mock_audio_file_is_nonempty(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "1706.03762", output_dir=str(tmp_path), mock=True
        )
        assert Path(result["audio_path"]).stat().st_size > 0

    def test_mock_dialogue_has_speakers(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "1706.03762", output_dir=str(tmp_path), mock=True
        )
        assert "ALEX:" in result["dialogue"] or "SAM:" in result["dialogue"]

    def test_custom_output_path_respected(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        custom = str(tmp_path / "my_custom_podcast.mp3")
        result = convert_paper_to_podcast(
            "1706.03762", output_path=custom, mock=True
        )
        assert result["audio_path"] == custom
        assert Path(custom).exists()

    def test_creates_output_dir_if_missing(self, tmp_path):
        new_dir = str(tmp_path / "nonexistent" / "subdir")
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "1706.03762", output_dir=new_dir, mock=True
        )
        assert Path(new_dir).exists()
        assert Path(result["audio_path"]).exists()

    def test_arxiv_id_stored_in_result(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "2401.99999", output_dir=str(tmp_path), mock=True
        )
        assert result["arxiv_id"] == "2401.99999"

    def test_mock_paper_has_title(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "1706.03762", output_dir=str(tmp_path), mock=True
        )
        assert isinstance(result["title"], str)
        assert len(result["title"]) > 0

    def test_mock_paper_has_authors_list(self, tmp_path):
        from arxiv_podcast.pipeline import convert_paper_to_podcast
        result = convert_paper_to_podcast(
            "1706.03762", output_dir=str(tmp_path), mock=True
        )
        assert isinstance(result["authors"], list)

    def test_full_pipeline_with_mocked_dependencies(self, tmp_path, monkeypatch):
        """Test the real pipeline flow with all external calls mocked."""
        from unittest.mock import patch, MagicMock
        from pydub import AudioSegment

        mock_paper = {
            "title": "Test Paper",
            "authors": ["Test Author"],
            "abstract": "Test abstract.",
            "pdf_path": "/tmp/fake.pdf",
            "arxiv_id": "9999.00001",
            "url": "https://arxiv.org/abs/9999.00001",
            "published": "2024-01-01",
            "categories": ["cs.AI"],
        }

        with patch("arxiv_podcast.pipeline.fetch_paper", return_value=mock_paper), \
             patch("os.path.exists", return_value=True), \
             patch("arxiv_podcast.pipeline.extract_text", return_value="Extracted text."), \
             patch("arxiv_podcast.pipeline.rewrite_as_dialogue",
                   return_value="ALEX: Hello.\nSAM: World."), \
             patch("arxiv_podcast.pipeline.generate_audio",
                   return_value=str(tmp_path / "out.mp3")) as mock_gen:

            # Create dummy output file so path exists
            (tmp_path / "out.mp3").write_bytes(b"fake mp3")

            from arxiv_podcast.pipeline import convert_paper_to_podcast
            result = convert_paper_to_podcast(
                "9999.00001",
                output_dir=str(tmp_path),
                mock=False,
            )

        assert result["title"] == "Test Paper"
        mock_gen.assert_called_once()
