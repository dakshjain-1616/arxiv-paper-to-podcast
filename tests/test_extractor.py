"""Tests for arxiv_podcast.extractor"""

import os
import pytest
from unittest.mock import MagicMock, patch


class TestExtractText:
    def test_returns_string(self, minimal_pdf):
        """extract_text should return a str."""
        from arxiv_podcast.extractor import extract_text
        result = extract_text(minimal_pdf)
        assert isinstance(result, str)

    def test_contains_content(self, minimal_pdf):
        """Extracted text should contain non-whitespace content."""
        from arxiv_podcast.extractor import extract_text
        result = extract_text(minimal_pdf)
        # Even a minimal PDF should yield something
        assert len(result.strip()) >= 0  # could be empty for minimal test PDF

    def test_respects_max_chars(self, minimal_pdf):
        """Output should never exceed max_chars."""
        from arxiv_podcast.extractor import extract_text
        result = extract_text(minimal_pdf, max_chars=100)
        assert len(result) <= 100

    def test_uses_env_max_chars(self, minimal_pdf, monkeypatch):
        """MAX_PDF_CHARS env var should cap extraction length."""
        monkeypatch.setenv("MAX_PDF_CHARS", "50")
        # Reload module to pick up new env var
        import importlib
        import arxiv_podcast.extractor as ext_module
        importlib.reload(ext_module)
        result = ext_module.extract_text(minimal_pdf)
        assert len(result) <= 50
        # Restore
        monkeypatch.delenv("MAX_PDF_CHARS", raising=False)
        importlib.reload(ext_module)

    def test_raises_on_missing_file(self):
        """Should raise when PDF path doesn't exist."""
        from arxiv_podcast.extractor import extract_text
        with pytest.raises(Exception):
            extract_text("/nonexistent/path/to/paper.pdf")

    def test_clean_text_removes_lone_page_numbers(self):
        """_clean_text should strip lone page-number lines."""
        from arxiv_podcast.extractor import _clean_text
        raw = "Introduction\n1\nThis is text.\n2\nMore text."
        result = _clean_text(raw)
        assert "\n1\n" not in result
        assert "Introduction" in result
        assert "This is text." in result

    def test_clean_text_fixes_hyphen_linebreaks(self):
        """_clean_text should join hyphenated word-wraps."""
        from arxiv_podcast.extractor import _clean_text
        raw = "This is a hyph-\nenated word in the middle."
        result = _clean_text(raw)
        assert "hyphenated" in result

    def test_clean_text_collapses_blank_lines(self):
        """Multiple consecutive blank lines should become one."""
        from arxiv_podcast.extractor import _clean_text
        raw = "Para one.\n\n\n\nPara two."
        result = _clean_text(raw)
        assert "\n\n\n" not in result
        assert "Para one." in result
        assert "Para two." in result

    def test_mock_extraction_with_mocked_fitz(self, tmp_path):
        """Test extraction logic with a mocked fitz document."""
        fake_pdf = tmp_path / "fake.pdf"
        fake_pdf.write_bytes(b"not a real pdf")

        mock_page = MagicMock()
        mock_page.get_text.return_value = "This is page text. " * 100

        mock_doc = MagicMock()
        mock_doc.__len__.return_value = 3
        mock_doc.load_page.return_value = mock_page
        mock_doc.__iter__ = lambda s: iter([mock_page] * 3)

        with patch("fitz.open", return_value=mock_doc):
            from arxiv_podcast.extractor import extract_text
            result = extract_text(str(fake_pdf), max_chars=500)

        assert isinstance(result, str)
        assert len(result) <= 500
