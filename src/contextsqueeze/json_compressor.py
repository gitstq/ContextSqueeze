"""JSON/structured data compressor — SmartCrusher algorithm."""

from __future__ import annotations

import json
import re
from typing import Any


class JSONCompressor:
    """Compress JSON and structured data with high fidelity."""

    def __init__(self) -> None:
        """Initialize compressor."""
        self._stats = {"calls": 0, "bytes_saved": 0}

    def compress(
        self, text: str, target_ratio: float | None = None
    ) -> tuple[str, dict[str, Any]]:
        """Compress JSON text.

        Strategy:
        1. Minify (remove whitespace)
        2. Truncate long string values
        3. Truncate long arrays (keep first N + count)
        4. Truncate long objects (keep key + type info)
        """
        self._stats["calls"] += 1
        original_len = len(text)

        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return text, {"error": "invalid_json", "fallback": True}

        ratio = target_ratio or 0.7
        max_depth = self._calculate_max_depth(data)

        compressed_data = self._compress_value(data, ratio, depth=0, max_depth=max_depth)
        result = json.dumps(compressed_data, ensure_ascii=False, separators=(",", ":"))

        self._stats["bytes_saved"] += original_len - len(result)

        metadata = {
            "strategy": "smart_crusher",
            "max_depth": max_depth,
            "target_ratio": ratio,
        }
        return result, metadata

    def _calculate_max_depth(self, data: Any, current: int = 0) -> int:
        """Calculate the maximum depth of nested structures."""
        if isinstance(data, dict):
            if not data:
                return current
            return max(
                self._calculate_max_depth(v, current + 1) for v in data.values()
            )
        elif isinstance(data, list):
            if not data:
                return current
            return max(self._calculate_max_depth(item, current + 1) for item in data)
        return current

    def _compress_value(
        self, value: Any, ratio: float, depth: int, max_depth: int
    ) -> Any:
        """Recursively compress a JSON value."""
        if isinstance(value, dict):
            return self._compress_dict(value, ratio, depth, max_depth)
        elif isinstance(value, list):
            return self._compress_list(value, ratio, depth, max_depth)
        elif isinstance(value, str):
            return self._compress_string(value, ratio, depth, max_depth)
        else:
            return value

    def _compress_dict(
        self, obj: dict[str, Any], ratio: float, depth: int, max_depth: int
    ) -> dict[str, Any]:
        """Compress a dictionary."""
        result: dict[str, Any] = {}

        # If very deep, just keep keys with type info
        if depth > max(2, max_depth - 2):
            for k, v in obj.items():
                result[k] = self._type_summary(v)
            return result

        for k, v in obj.items():
            result[k] = self._compress_value(v, ratio, depth + 1, max_depth)

        return result

    def _compress_list(
        self, arr: list[Any], ratio: float, depth: int, max_depth: int
    ) -> list[Any] | dict[str, Any]:
        """Compress a list."""
        if not arr:
            return arr

        # For homogeneous arrays of primitives, summarize
        if len(arr) > 10 and all(type(x) is type(arr[0]) for x in arr):
            if isinstance(arr[0], (int, float, bool)):
                return {
                    "__type": "array",
                    "__count": len(arr),
                    "__item_type": type(arr[0]).__name__,
                    "__first": arr[:3],
                    "__last": arr[-1:] if len(arr) > 3 else [],
                }

        # Keep more items for shallow structures
        keep_count = max(3, int(len(arr) * (1 - ratio)))
        keep_count = min(keep_count, 20)

        if len(arr) <= keep_count:
            return [
                self._compress_value(item, ratio, depth + 1, max_depth)
                for item in arr
            ]

        compressed = [
            self._compress_value(item, ratio, depth + 1, max_depth)
            for item in arr[:keep_count]
        ]
        compressed.append(f"... ({len(arr) - keep_count} more)")
        return compressed

    def _compress_string(
        self, s: str, ratio: float, depth: int, max_depth: int
    ) -> str:
        """Compress a string value."""
        if len(s) <= 100:
            return s

        # Long strings: keep beginning and end
        keep = max(30, int(100 * (1 - ratio)))
        if len(s) > keep * 2 + 20:
            return s[:keep] + f" [...{len(s) - keep * 2} chars...] " + s[-keep:]
        return s

    def _type_summary(self, value: Any) -> str | dict[str, Any]:
        """Generate a type summary for deep nesting."""
        if isinstance(value, list):
            if not value:
                return "[]"
            return {
                "__type": "array",
                "__count": len(value),
                "__item_type": type(value[0]).__name__,
            }
        elif isinstance(value, dict):
            return {
                "__type": "object",
                "__keys": list(value.keys())[:10],
            }
        elif isinstance(value, str):
            return f"<str:{len(value)}>"
        else:
            return f"<{type(value).__name__}>"

    def get_stats(self) -> dict[str, Any]:
        """Get compressor statistics."""
        return self._stats.copy()
