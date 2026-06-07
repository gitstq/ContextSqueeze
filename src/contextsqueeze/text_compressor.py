"""Text compressor — intelligent summarization and truncation."""

from __future__ import annotations

import re
from typing import Any


class TextCompressor:
    """Compress plain text using multiple strategies."""

    # Common stop words (can be removed for very high compression)
    STOP_WORDS = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been",
        "being", "have", "has", "had", "do", "does", "did", "will",
        "would", "could", "should", "may", "might", "must", "shall",
        "can", "need", "dare", "ought", "used", "to", "of", "in",
        "for", "on", "with", "at", "by", "from", "as", "into",
        "through", "during", "before", "after", "above", "below",
        "between", "under", "and", "but", "or", "yet", "so",
        "if", "because", "although", "though", "while", "where",
        "when", "that", "which", "who", "whom", "whose", "what",
        "this", "these", "those", "i", "you", "he", "she", "it",
        "we", "they", "me", "him", "her", "us", "them", "my",
        "your", "his", "its", "our", "their", "mine", "yours",
        "hers", "ours", "theirs", "myself", "yourself", "himself",
        "herself", "itself", "ourselves", "yourselves", "themselves",
    }

    def __init__(self) -> None:
        """Initialize compressor."""
        self._stats = {"calls": 0, "bytes_saved": 0}

    def compress(
        self, text: str, target_ratio: float | None = None
    ) -> tuple[str, dict[str, Any]]:
        """Compress text.

        Strategy:
        1. If very short, return as-is
        2. If structured (bullet points, numbered), preserve structure
        3. If narrative, extract key sentences
        4. If very long, aggressive truncation with key phrase extraction
        """
        self._stats["calls"] += 1
        original_len = len(text)
        ratio = target_ratio or 0.6

        if len(text) < 200:
            return text, {"strategy": "passthrough", "reason": "too_short"}

        # Detect text structure
        structure = self._detect_structure(text)

        if structure == "structured":
            compressed = self._compress_structured(text, ratio)
        elif structure == "narrative":
            compressed = self._compress_narrative(text, ratio)
        else:
            compressed = self._compress_generic(text, ratio)

        self._stats["bytes_saved"] += original_len - len(compressed)

        metadata = {
            "strategy": "text_compressor",
            "structure": structure,
            "target_ratio": ratio,
        }
        return compressed, metadata

    def _detect_structure(self, text: str) -> str:
        """Detect text structure type."""
        lines = text.split("\n")

        # Check for structured content
        bullet_count = sum(1 for line in lines if re.match(r"^\s*[-*•]\s", line))
        numbered_count = sum(1 for line in lines if re.match(r"^\s*\d+[.)]\s", line))
        header_count = sum(1 for line in lines if re.match(r"^#{1,6}\s", line))

        total_lines = len([l for l in lines if l.strip()])
        if total_lines == 0:
            return "generic"

        structured_ratio = (bullet_count + numbered_count + header_count) / total_lines
        if structured_ratio > 0.3:
            return "structured"

        # Check for narrative (long paragraphs)
        avg_line_len = sum(len(l) for l in lines) / max(len(lines), 1)
        if avg_line_len > 80:
            return "narrative"

        return "generic"

    def _compress_structured(self, text: str, ratio: float) -> str:
        """Compress structured text (lists, headers)."""
        lines = text.split("\n")
        result: list[str] = []

        # Keep headers and first N items per section
        keep_count = max(3, int(10 * (1 - ratio)))
        current_section_items = 0
        in_section = False

        for line in lines:
            stripped = line.strip()

            # Always keep headers
            if re.match(r"^#{1,6}\s", stripped):
                result.append(line)
                current_section_items = 0
                in_section = True
                continue

            # Keep bullet/numbered items up to limit
            if re.match(r"^\s*[-*•]\s", stripped) or re.match(r"^\s*\d+[.)]\s", stripped):
                if current_section_items < keep_count:
                    result.append(line)
                    current_section_items += 1
                elif current_section_items == keep_count:
                    result.append(f"  ... (more items)")
                    current_section_items += 1
                continue

            # Keep blank lines for structure
            if stripped == "":
                result.append(line)
                continue

            # For other lines, keep if short
            if len(stripped) < 100:
                result.append(line)

        return "\n".join(result)

    def _compress_narrative(self, text: str, ratio: float) -> str:
        """Compress narrative text using sentence extraction."""
        sentences = self._split_sentences(text)

        if len(sentences) <= 3:
            return text

        # Score sentences by importance
        scores = self._score_sentences(sentences)

        # Keep top sentences based on ratio
        keep_count = max(2, int(len(sentences) * (1 - ratio)))
        keep_count = min(keep_count, 20)

        # Always keep first and last sentence for context
        top_indices = sorted(
            range(len(sentences)),
            key=lambda i: scores[i],
            reverse=True,
        )[:keep_count]

        # Ensure first and last are included
        if 0 not in top_indices:
            top_indices = [0] + top_indices[:-1]
        if len(sentences) - 1 not in top_indices and len(sentences) > 1:
            top_indices = top_indices[:-1] + [len(sentences) - 1]

        top_indices = sorted(set(top_indices))

        result = []
        for i in top_indices:
            result.append(sentences[i])

        if len(top_indices) < len(sentences):
            result.append(f"\n[... {len(sentences) - len(top_indices)} sentences omitted ...]")

        return " ".join(result)

    def _compress_generic(self, text: str, ratio: float) -> str:
        """Generic compression for mixed content."""
        # Simple truncation with preservation of beginning and end
        keep = max(100, int(len(text) * (1 - ratio) / 2))

        if len(text) > keep * 2 + 50:
            return (
                text[:keep]
                + f"\n\n[... {len(text) - keep * 2} characters omitted ...]\n\n"
                + text[-keep:]
            )

        # For text that doesn't meet truncation threshold, try to remove redundancy
        lines = text.split("\n")
        if len(lines) > 5:
            # Keep first 3 and last 2 lines, indicate omission
            return "\n".join(lines[:3] + [f"... ({len(lines) - 5} lines omitted) ..."] + lines[-2:])

        return text

    def _split_sentences(self, text: str) -> list[str]:
        """Split text into sentences."""
        # Handle common sentence endings
        pattern = r'(?<=[.!?])\s+(?=[A-Z"\'\(])'
        sentences = re.split(pattern, text)
        return [s.strip() for s in sentences if s.strip()]

    def _score_sentences(self, sentences: list[str]) -> list[float]:
        """Score sentences by importance."""
        # Build word frequency
        word_freq: dict[str, int] = {}
        for sent in sentences:
            words = self._extract_words(sent.lower())
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1

        # Score each sentence
        scores = []
        for i, sent in enumerate(sentences):
            words = self._extract_words(sent.lower())
            if not words:
                scores.append(0.0)
                continue

            # Frequency score
            freq_score = sum(word_freq.get(w, 0) for w in words) / len(words)

            # Position score (first and last sentences are more important)
            position_score = 1.0
            if i == 0 or i == len(sentences) - 1:
                position_score = 2.0
            elif i < len(sentences) * 0.2 or i > len(sentences) * 0.8:
                position_score = 1.5

            # Length penalty (very short/long sentences less important)
            length_score = 1.0
            if len(words) < 3:
                length_score = 0.5
            elif len(words) > 30:
                length_score = 0.8

            # Keyword bonus
            keyword_bonus = 0.0
            keywords = ["important", "key", "main", "primary", "critical",
                       "essential", "significant", "crucial", "vital"]
            for kw in keywords:
                if kw in sent.lower():
                    keyword_bonus += 0.5

            scores.append(freq_score * position_score * length_score + keyword_bonus)

        return scores

    def _extract_words(self, text: str) -> list[str]:
        """Extract meaningful words from text."""
        words = re.findall(r"\b[a-zA-Z]{3,}\b", text)
        return [w for w in words if w not in self.STOP_WORDS]

    def get_stats(self) -> dict[str, Any]:
        """Get compressor statistics."""
        return self._stats.copy()
