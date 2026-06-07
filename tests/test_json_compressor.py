"""Tests for JSON compressor."""

import json

import pytest

from contextsqueeze.json_compressor import JSONCompressor


class TestJSONCompressor:
    """Test JSON compression."""

    def test_compress_simple_object(self) -> None:
        """Test compressing a simple JSON object."""
        compressor = JSONCompressor()
        data = {"name": "test", "value": 42}
        text = json.dumps(data, indent=2)

        result, meta = compressor.compress(text)

        assert result == '{"name":"test","value":42}'
        assert meta["strategy"] == "smart_crusher"

    def test_compress_long_array(self) -> None:
        """Test compressing array with many items."""
        compressor = JSONCompressor()
        data = {"items": list(range(100))}
        text = json.dumps(data)

        result, meta = compressor.compress(text)

        assert len(result) < len(text)
        assert "__count" in result or "..." in result

    def test_compress_nested_object(self) -> None:
        """Test compressing deeply nested object."""
        compressor = JSONCompressor()
        data = {
            "level1": {
                "level2": {
                    "level3": {
                        "level4": {"data": "deep"}
                    }
                }
            }
        }
        text = json.dumps(data, indent=2)

        result, meta = compressor.compress(text)

        assert len(result) < len(text)

    def test_compress_long_strings(self) -> None:
        """Test compressing object with long string values."""
        compressor = JSONCompressor()
        data = {
            "description": "This is a very long description " * 50,
            "short": "ok",
        }
        text = json.dumps(data)

        result, meta = compressor.compress(text)

        assert "[..." in result or len(result) < len(text)

    def test_invalid_json_fallback(self) -> None:
        """Test fallback for invalid JSON."""
        compressor = JSONCompressor()
        text = "not json at all"

        result, meta = compressor.compress(text)

        assert result == text
        assert meta.get("error") == "invalid_json"

    def test_empty_json(self) -> None:
        """Test compressing empty JSON."""
        compressor = JSONCompressor()

        result, meta = compressor.compress("{}")
        assert result == "{}"

    def test_stats_tracking(self) -> None:
        """Test statistics tracking."""
        compressor = JSONCompressor()
        assert compressor.get_stats()["calls"] == 0

        compressor.compress('{"a": 1}')
        stats = compressor.get_stats()

        assert stats["calls"] == 1
        assert stats["bytes_saved"] >= 0
