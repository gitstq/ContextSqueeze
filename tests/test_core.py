"""Tests for core module."""

from contextsqueeze.core import (
    CompressorType,
    ContextSqueeze,
    _detect_type,
    _estimate_tokens,
    compress,
    get_stats,
)


class TestEstimateTokens:
    """Test token estimation."""

    def test_empty(self) -> None:
        """Test empty string."""
        assert _estimate_tokens("") == 0

    def test_english(self) -> None:
        """Test English text."""
        text = "hello world"
        assert _estimate_tokens(text) > 0

    def test_cjk(self) -> None:
        """Test CJK text."""
        text = "你好世界"
        assert _estimate_tokens(text) > 0


class TestDetectType:
    """Test type detection."""

    def test_json_object(self) -> None:
        """Test JSON object detection."""
        assert _detect_type('{"a": 1}') == CompressorType.JSON

    def test_json_array(self) -> None:
        """Test JSON array detection."""
        assert _detect_type('[1, 2, 3]') == CompressorType.JSON

    def test_code(self) -> None:
        """Test code detection."""
        assert _detect_type("def hello():\n    pass") == CompressorType.CODE

    def test_text(self) -> None:
        """Test text detection."""
        assert _detect_type("Hello world") == CompressorType.TEXT


class TestContextSqueeze:
    """Test main compression engine."""

    def test_compress_json(self) -> None:
        """Test JSON compression."""
        squeeze = ContextSqueeze()
        result = squeeze.compress('{"a": 1, "b": 2}')

        assert result.compressor_used == CompressorType.JSON
        assert result.savings >= 0

    def test_compress_code(self) -> None:
        """Test code compression."""
        squeeze = ContextSqueeze()
        code = """
def hello():
    x = 1
    return x
"""
        result = squeeze.compress(code)

        assert result.compressor_used == CompressorType.CODE

    def test_compress_text(self) -> None:
        """Test text compression."""
        squeeze = ContextSqueeze()
        text = "Hello world. " * 100
        result = squeeze.compress(text)

        assert result.compressor_used == CompressorType.TEXT

    def test_auto_detection(self) -> None:
        """Test auto type detection."""
        squeeze = ContextSqueeze()

        json_result = squeeze.compress('{"test": true}')
        assert json_result.compressor_used == CompressorType.JSON

        code_result = squeeze.compress("def f(): pass")
        assert code_result.compressor_used == CompressorType.CODE

    def test_target_ratio(self) -> None:
        """Test target ratio parameter."""
        squeeze = ContextSqueeze()
        text = "Hello world. " * 200

        result_low = squeeze.compress(text, target_ratio=0.3)
        result_high = squeeze.compress(text, target_ratio=0.8)

        assert result_low.compressed_tokens <= result_high.compressed_tokens

    def test_no_expansion(self) -> None:
        """Test that compression never expands."""
        squeeze = ContextSqueeze()
        text = "x"
        result = squeeze.compress(text)

        assert result.compressed_tokens <= result.original_tokens

    def test_result_dict(self) -> None:
        """Test result to_dict."""
        squeeze = ContextSqueeze()
        result = squeeze.compress('{"a": 1}')
        d = result.to_dict()

        assert "savings" in d
        assert "savings_percent" in d
        assert "compressor_used" in d

    def test_result_json(self) -> None:
        """Test result to_json."""
        squeeze = ContextSqueeze()
        result = squeeze.compress('{"a": 1}')
        json_str = result.to_json()

        assert "savings" in json_str
        assert "compressor_used" in json_str

    def test_get_stats(self) -> None:
        """Test getting stats."""
        squeeze = ContextSqueeze()
        stats = squeeze.get_stats()

        assert "version" in stats
        assert "compressors" in stats


class TestConvenienceFunctions:
    """Test convenience functions."""

    def test_compress_function(self) -> None:
        """Test compress() function."""
        result = compress('{"test": true}')
        assert result.compressor_used == CompressorType.JSON

    def test_get_stats_function(self) -> None:
        """Test get_stats() function."""
        stats = get_stats()
        assert "version" in stats
