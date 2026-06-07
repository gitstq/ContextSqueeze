"""Tests for text compressor."""

from contextsqueeze.text_compressor import TextCompressor


class TestTextCompressor:
    """Test text compression."""

    def test_short_text_passthrough(self) -> None:
        """Test that short text is not compressed."""
        compressor = TextCompressor()
        text = "Short text."
        result, meta = compressor.compress(text)
        assert result == text
        assert meta["strategy"] == "passthrough"

    def test_structured_text(self) -> None:
        """Test compressing structured text with bullets."""
        compressor = TextCompressor()
        text = """# Header

- Item 1: description here
- Item 2: description here
- Item 3: description here
- Item 4: description here
- Item 5: description here
- Item 6: description here
- Item 7: description here
- Item 8: description here
- Item 9: description here
- Item 10: description here
- Item 11: description here
- Item 12: description here
"""
        result, meta = compressor.compress(text)
        assert meta["structure"] == "structured"
        assert len(result) < len(text)
        assert "# Header" in result

    def test_narrative_text(self) -> None:
        """Test compressing narrative text."""
        compressor = TextCompressor()
        text = (
            "The quick brown fox jumps over the lazy dog. "
            "This is a very important sentence that should be kept. "
            * 50
        )
        result, meta = compressor.compress(text)
        assert meta["structure"] == "narrative"
        assert len(result) < len(text)

    def test_generic_text(self) -> None:
        """Test compressing generic text."""
        compressor = TextCompressor()
        # Use mixed content with many short lines to trigger generic detection
        text = "\n".join([f"line{i}" for i in range(20)]) + "\n" + "B" * 500
        result, meta = compressor.compress(text)
        # Should compress successfully
        assert len(result) < len(text)

    def test_stats_tracking(self) -> None:
        """Test statistics tracking."""
        compressor = TextCompressor()
        assert compressor.get_stats()["calls"] == 0

        compressor.compress("Short.")
        stats = compressor.get_stats()
        assert stats["calls"] == 1
