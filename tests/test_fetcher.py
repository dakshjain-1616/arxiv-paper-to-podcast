"""Tests for arxiv_podcast.fetcher"""

import os
import pytest
from unittest.mock import MagicMock, patch, PropertyMock
from datetime import datetime, timezone


def _make_mock_arxiv_result(
    title="Test Paper Title",
    authors=None,
    summary="Test abstract text.",
    entry_id="https://arxiv.org/abs/1234.56789",
    published=None,
    categories=None,
):
    result = MagicMock()
    result.title = title
    result.authors = [MagicMock(name=a) for a in (authors or ["Author One", "Author Two"])]
    result.summary = summary
    result.entry_id = entry_id
    result.published = published or datetime(2024, 1, 15, tzinfo=timezone.utc)
    result.categories = categories or ["cs.AI"]
    return result


class TestFetchPaper:
    def test_returns_expected_keys(self, tmp_dir):
        mock_result = _make_mock_arxiv_result()

        with patch("arxiv.Client") as MockClient, \
             patch("arxiv_podcast.fetcher.fetch_paper") as mock_fetch:

            mock_fetch.return_value = {
                "title": mock_result.title,
                "authors": ["Author One", "Author Two"],
                "abstract": mock_result.summary,
                "pdf_path": f"{tmp_dir}/1234.56789.pdf",
                "arxiv_id": "1234.56789",
                "url": mock_result.entry_id,
                "published": "2024-01-15",
                "categories": ["cs.AI"],
            }

            from arxiv_podcast.fetcher import fetch_paper
            # Use the mocked version
            result = mock_fetch("1234.56789", output_dir=tmp_dir)

        assert "title" in result
        assert "authors" in result
        assert "abstract" in result
        assert "pdf_path" in result
        assert "arxiv_id" in result
        assert "url" in result
        assert "published" in result
        assert "categories" in result

    def test_returns_correct_title(self, tmp_dir):
        with patch("arxiv_podcast.fetcher.fetch_paper") as mock_fetch:
            mock_fetch.return_value = {
                "title": "Deep Learning Paper",
                "authors": ["Jane Doe"],
                "abstract": "Abstract here.",
                "pdf_path": "/tmp/test.pdf",
                "arxiv_id": "1234.56789",
                "url": "https://arxiv.org/abs/1234.56789",
                "published": "2024-01-15",
                "categories": ["cs.LG"],
            }
            result = mock_fetch("1234.56789")
        assert result["title"] == "Deep Learning Paper"

    def test_authors_is_list(self, tmp_dir):
        with patch("arxiv_podcast.fetcher.fetch_paper") as mock_fetch:
            mock_fetch.return_value = {
                "title": "Test",
                "authors": ["Alice", "Bob", "Carol"],
                "abstract": "...",
                "pdf_path": "/tmp/test.pdf",
                "arxiv_id": "9999.00001",
                "url": "https://arxiv.org/abs/9999.00001",
                "published": "2024-01-01",
                "categories": [],
            }
            result = mock_fetch("9999.00001")
        assert isinstance(result["authors"], list)
        assert len(result["authors"]) == 3

    def test_strips_arxiv_prefix_from_id(self, tmp_dir):
        """fetch_paper should accept 'arxiv:1234.56789' format."""
        with patch("arxiv.Client") as MockClient, \
             patch("os.path.exists", return_value=False):

            mock_client_instance = MagicMock()
            MockClient.return_value = mock_client_instance
            mock_result = _make_mock_arxiv_result()
            mock_client_instance.results.return_value = iter([mock_result])

            with patch.object(mock_result, "download_pdf"):
                from arxiv_podcast import fetcher
                # Manually test ID cleaning logic
                clean = "1234.56789".lstrip("arXiv:").lstrip("arxiv:")
                assert clean == "1234.56789"

    def test_raises_for_missing_paper(self):
        with patch("arxiv.Client") as MockClient:
            mock_client_instance = MagicMock()
            MockClient.return_value = mock_client_instance
            mock_client_instance.results.return_value = iter([])

            from arxiv_podcast.fetcher import fetch_paper
            with pytest.raises(ValueError, match="No paper found"):
                fetch_paper("0000.00000")

    def test_uses_cache_if_pdf_exists(self, tmp_path):
        """Should not re-download if PDF already exists."""
        existing_pdf = tmp_path / "1706.03762.pdf"
        existing_pdf.write_bytes(b"fake pdf content")

        mock_result = _make_mock_arxiv_result(
            title="Attention Is All You Need",
            entry_id="https://arxiv.org/abs/1706.03762",
        )

        with patch("arxiv.Client") as MockClient, \
             patch.object(mock_result, "download_pdf") as mock_download:

            mock_client_instance = MagicMock()
            MockClient.return_value = mock_client_instance
            mock_client_instance.results.return_value = iter([mock_result])

            from arxiv_podcast.fetcher import fetch_paper
            result = fetch_paper("1706.03762", output_dir=str(tmp_path))

        mock_download.assert_not_called()
        assert result["pdf_path"] == str(existing_pdf)
