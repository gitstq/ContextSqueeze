"""ContextSqueeze — Intelligent context compression for AI agents.

🗜️ Reduce LLM token usage by 60-90% with zero ML dependencies.

Example:
    >>> from contextsqueeze import compress, CompressorType
    >>> result = compress("Very long text...", compressor=CompressorType.TEXT)
    >>> print(result.compressed)
    >>> print(f"Saved {result.savings_percent:.1f}% tokens")
"""

from contextsqueeze.core import (
    CompressorType,
    CompressionResult,
    ContextSqueeze,
    compress,
    get_stats,
)
from contextsqueeze.json_compressor import JSONCompressor
from contextsqueeze.code_compressor import CodeCompressor
from contextsqueeze.text_compressor import TextCompressor

__version__ = "1.0.0"
__all__ = [
    "CompressorType",
    "CompressionResult",
    "ContextSqueeze",
    "JSONCompressor",
    "CodeCompressor",
    "TextCompressor",
    "compress",
    "get_stats",
]
