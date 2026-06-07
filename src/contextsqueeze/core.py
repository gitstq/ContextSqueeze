"""Core compression engine and public API."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any

from contextsqueeze.json_compressor import JSONCompressor
from contextsqueeze.code_compressor import CodeCompressor
from contextsqueeze.text_compressor import TextCompressor


class CompressorType(Enum):
    """Available compressor types."""

    AUTO = auto()
    JSON = auto()
    CODE = auto()
    TEXT = auto()


@dataclass(frozen=True)
class CompressionResult:
    """Result of a compression operation."""

    original: str
    compressed: str
    original_tokens: int
    compressed_tokens: int
    compressor_used: CompressorType
    metadata: dict[str, Any] | None = None

    @property
    def savings(self) -> int:
        """Absolute token savings."""
        return self.original_tokens - self.compressed_tokens

    @property
    def savings_percent(self) -> float:
        """Percentage of tokens saved."""
        if self.original_tokens == 0:
            return 0.0
        return (self.savings / self.original_tokens) * 100

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "original_length": len(self.original),
            "compressed_length": len(self.compressed),
            "original_tokens": self.original_tokens,
            "compressed_tokens": self.compressed_tokens,
            "savings": self.savings,
            "savings_percent": round(self.savings_percent, 2),
            "compressor_used": self.compressor_used.name,
            "metadata": self.metadata or {},
        }

    def to_json(self, indent: int | None = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


def _estimate_tokens(text: str) -> int:
    """Estimate token count using a simple heuristic.

    This is a fast, zero-dependency approximation.
    On average, 1 token ≈ 4 characters for English text,
    and ≈ 2 characters for CJK text.
    """
    if not text:
        return 0

    total_chars = len(text)
    cjk_chars = sum(1 for c in text if "\u4e00" <= c <= "\u9fff" or "\u3400" <= c <= "\u4dbf")
    non_cjk_chars = total_chars - cjk_chars

    # CJK: ~2 chars/token, others: ~4 chars/token
    return max(1, int((cjk_chars / 2) + (non_cjk_chars / 4)))


def _detect_type(text: str) -> CompressorType:
    """Auto-detect the content type."""
    stripped = text.strip()
    if not stripped:
        return CompressorType.TEXT

    # Check for JSON
    if (stripped.startswith("{") and stripped.endswith("}")) or \
       (stripped.startswith("[") and stripped.endswith("]")):
        try:
            json.loads(stripped)
            return CompressorType.JSON
        except json.JSONDecodeError:
            pass

    # Check for code (simple heuristics)
    code_indicators = [
        "def ", "class ", "import ", "from ", "function ", "const ",
        "let ", "var ", "#include", "using ", "package ", "module ",
        "<?php", "#!/", "=>", "::", "self.", "this.",
    ]
    code_score = sum(1 for indicator in code_indicators if indicator in stripped)
    # Also check for @decorator pattern
    if "@" in stripped:
        lines = stripped.split("\n")
        for line in lines:
            if line.strip().startswith("@") and not line.strip().startswith("@media"):
                code_score += 1
                break
    if code_score >= 1:
        return CompressorType.CODE

    return CompressorType.TEXT


class ContextSqueeze:
    """Main compression engine."""

    def __init__(self) -> None:
        """Initialize compressors."""
        self._json = JSONCompressor()
        self._code = CodeCompressor()
        self._text = TextCompressor()

    def compress(
        self,
        text: str,
        compressor: CompressorType = CompressorType.AUTO,
        target_ratio: float | None = None,
    ) -> CompressionResult:
        """Compress text using the specified compressor.

        Args:
            text: The text to compress.
            compressor: Type of compressor to use. AUTO detects automatically.
            target_ratio: Optional target compression ratio (0.0-1.0).

        Returns:
            CompressionResult with original and compressed text.
        """
        if compressor == CompressorType.AUTO:
            compressor = _detect_type(text)

        original_tokens = _estimate_tokens(text)

        if compressor == CompressorType.JSON:
            compressed, metadata = self._json.compress(text, target_ratio)
        elif compressor == CompressorType.CODE:
            compressed, metadata = self._code.compress(text, target_ratio)
        else:
            compressed, metadata = self._text.compress(text, target_ratio)

        compressed_tokens = _estimate_tokens(compressed)

        # Ensure we don't accidentally expand
        if compressed_tokens > original_tokens:
            compressed = text
            compressed_tokens = original_tokens
            metadata = {"fallback": "original_preserved"}

        return CompressionResult(
            original=text,
            compressed=compressed,
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            compressor_used=compressor,
            metadata=metadata,
        )

    def get_stats(self) -> dict[str, Any]:
        """Get compressor statistics."""
        return {
            "version": "1.0.0",
            "compressors": {
                "json": self._json.get_stats(),
                "code": self._code.get_stats(),
                "text": self._text.get_stats(),
            },
        }


# Global instance for convenience
_default_squeeze = ContextSqueeze()


def compress(
    text: str,
    compressor: CompressorType = CompressorType.AUTO,
    target_ratio: float | None = None,
) -> CompressionResult:
    """Convenience function to compress text.

    Args:
        text: The text to compress.
        compressor: Type of compressor to use.
        target_ratio: Optional target compression ratio.

    Returns:
        CompressionResult.
    """
    return _default_squeeze.compress(text, compressor, target_ratio)


def get_stats() -> dict[str, Any]:
    """Get global compressor statistics."""
    return _default_squeeze.get_stats()
