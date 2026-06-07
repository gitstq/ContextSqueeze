"""Code compressor — AST-aware compression for multiple languages."""

from __future__ import annotations

import re
from typing import Any


class CodeCompressor:
    """Compress source code while preserving structure and semantics."""

    # Language detection patterns
    LANGUAGE_PATTERNS = {
        "python": [
            r"^\s*def\s+",
            r"^\s*class\s+",
            r"^\s*import\s+",
            r"^\s*from\s+\S+\s+import",
            r"^\s*@\w+",
            r"\bself\.",
            r"\bprint\(",
        ],
        "javascript": [
            r"^\s*const\s+",
            r"^\s*let\s+",
            r"^\s*var\s+",
            r"=>",
            r"function\s+",
            r"require\(",
            r"console\.",
        ],
        "typescript": [
            r":\s*(string|number|boolean|any|void|never)",
            r"interface\s+",
            r"type\s+",
            r"export\s+(default\s+)?",
        ],
        "go": [
            r"^\s*func\s+",
            r"^\s*package\s+",
            r"^\s*import\s*\(",
            r":=",
            r"\berror\b",
        ],
        "rust": [
            r"^\s*fn\s+",
            r"^\s*use\s+",
            r"^\s*mod\s+",
            r"let\s+mut\s+",
            r"impl\s+",
            r"Result<",
        ],
        "java": [
            r"^\s*public\s+(class|interface|enum)",
            r"^\s*private\s+",
            r"^\s*import\s+java",
            r"System\.",
        ],
        "c": [
            r"^\s*#include",
            r"^\s*#define",
            r"\bint\s+\w+\s*\(",
            r"\bvoid\s*\*",
        ],
        "cpp": [
            r"^\s*#include",
            r"std::",
            r"class\s+\w+\s*\{",
            r"template\s*<",
        ],
    }

    def __init__(self) -> None:
        """Initialize compressor."""
        self._stats = {"calls": 0, "bytes_saved": 0}

    def compress(
        self, text: str, target_ratio: float | None = None
    ) -> tuple[str, dict[str, Any]]:
        """Compress source code.

        Strategy:
        1. Detect language
        2. Remove excessive blank lines
        3. Remove inline comments (preserve docstrings)
        4. Collapse long functions (signature + docstring + ellipsis)
        5. Remove trailing whitespace
        """
        self._stats["calls"] += 1
        original_len = len(text)
        ratio = target_ratio or 0.5

        language = self._detect_language(text)

        # Step 1: Remove excessive blank lines
        compressed = self._collapse_blank_lines(text)

        # Step 2: Remove inline comments
        compressed = self._remove_inline_comments(compressed, language)

        # Step 3: Collapse long functions/methods
        compressed = self._collapse_long_functions(compressed, language, ratio)

        # Step 4: Remove trailing whitespace
        compressed = self._remove_trailing_whitespace(compressed)

        self._stats["bytes_saved"] += original_len - len(compressed)

        metadata = {
            "strategy": "code_compressor",
            "language": language,
            "target_ratio": ratio,
        }
        return compressed, metadata

    def _detect_language(self, text: str) -> str:
        """Detect programming language from code."""
        scores: dict[str, int] = {}
        for lang, patterns in self.LANGUAGE_PATTERNS.items():
            score = sum(1 for p in patterns if re.search(p, text, re.MULTILINE))
            if score > 0:
                scores[lang] = score

        if not scores:
            # Fallback: check for basic Python indicators
            if "=" in text and "#" in text:
                return "python"
            return "unknown"
        return max(scores, key=scores.get)  # type: ignore[return-value]

    def _collapse_blank_lines(self, text: str) -> str:
        """Collapse 3+ consecutive blank lines into 2."""
        lines = text.split("\n")
        result: list[str] = []
        blank_count = 0

        for line in lines:
            if line.strip() == "":
                blank_count += 1
                if blank_count <= 2:
                    result.append(line)
            else:
                blank_count = 0
                result.append(line)

        return "\n".join(result)

    def _remove_inline_comments(self, text: str, language: str) -> str:
        """Remove inline comments while preserving docstrings."""
        lines = text.split("\n")
        result: list[str] = []
        in_docstring = False
        docstring_delim = None

        for line in lines:
            stripped = line.strip()

            # Handle docstrings
            if language == "python":
                if not in_docstring:
                    if stripped.startswith('"""') or stripped.startswith("'''"):
                        delim = stripped[:3]
                        if stripped.count(delim) < 2:
                            in_docstring = True
                            docstring_delim = delim
                        result.append(line)
                        continue
                else:
                    result.append(line)
                    if docstring_delim and docstring_delim in stripped:
                        in_docstring = False
                        docstring_delim = None
                    continue

            # Remove inline comments
            if language in ("python", "ruby", "shell"):
                # # comments - skip if inside string
                if "#" in line:
                    # Don't remove shebang or encoding
                    if stripped.startswith("#") and not stripped.startswith("#!/"):
                        continue
                    # Remove inline comments (only if # is not inside quotes)
                    comment_idx = self._find_comment_index(line)
                    if comment_idx >= 0:
                        line = line[:comment_idx].rstrip()
            elif language in ("javascript", "typescript", "java", "c", "cpp", "go", "rust"):
                # // comments
                if "//" in line:
                    comment_idx = line.find("//")
                    if comment_idx >= 0:
                        line = line[:comment_idx].rstrip()

            if line.strip():
                result.append(line)
            elif result and result[-1].strip():
                result.append(line)

        return "\n".join(result)

    def _collapse_long_functions(self, text: str, language: str, ratio: float) -> str:
        """Collapse long functions, keeping signature and docstring."""
        lines = text.split("\n")
        result: list[str] = []
        i = 0

        # Threshold: functions longer than this get collapsed
        threshold = max(10, int(30 * (1 - ratio)))

        while i < len(lines):
            line = lines[i]
            func_match = self._is_function_start(line, language)

            if func_match:
                # Find function boundaries
                func_lines = [line]
                i += 1
                indent = len(line) - len(line.lstrip())

                # Collect docstring/comment if present
                while i < len(lines):
                    next_line = lines[i]
                    next_indent = len(next_line) - len(next_line.lstrip())

                    if next_line.strip() == "":
                        func_lines.append(next_line)
                        i += 1
                        continue

                    if next_indent <= indent and not next_line.strip().startswith("@"):
                        break

                    func_lines.append(next_line)
                    i += 1

                if len(func_lines) > threshold:
                    # Collapse: keep signature + docstring + ellipsis
                    collapsed = self._extract_signature_and_docstring(
                        func_lines, language
                    )
                    result.extend(collapsed)
                    result.append(f"{' ' * (indent + 4)}# ... ({len(func_lines) - len(collapsed)} lines)")
                    result.append("")
                else:
                    result.extend(func_lines)
            else:
                result.append(line)
                i += 1

        return "\n".join(result)

    def _is_function_start(self, line: str, language: str) -> bool:
        """Check if a line starts a function/method."""
        stripped = line.strip()

        patterns = {
            "python": r"^\s*(async\s+)?def\s+\w+",
            "javascript": r"^\s*(async\s+)?function\s+\w+",
            "typescript": r"^\s*(async\s+)?function\s+\w+",
            "go": r"^\s*func\s+(\([^)]+\)\s+)?\w+",
            "rust": r"^\s*(async\s+)?fn\s+\w+",
            "java": r"^\s*(public|private|protected)\s+\w+\s+\w+\s*\(",
            "c": r"^\s*\w+\s+\w+\s*\(",
            "cpp": r"^\s*\w+\s+\w+\s*\(",
        }

        pattern = patterns.get(language, r"^\s*(def|function|func|fn)\s+")
        return bool(re.match(pattern, stripped))

    def _extract_signature_and_docstring(
        self, lines: list[str], language: str
    ) -> list[str]:
        """Extract function signature and docstring."""
        result = [lines[0]]  # Signature

        if language == "python":
            for line in lines[1:]:
                stripped = line.strip()
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    result.append(line)
                    # Collect until docstring ends
                    delim = stripped[:3]
                    if stripped.count(delim) < 2:
                        for next_line in lines[lines.index(line) + 1 :]:
                            result.append(next_line)
                            if delim in next_line.strip():
                                break
                    break

        return result

    def _remove_trailing_whitespace(self, text: str) -> str:
        """Remove trailing whitespace from each line."""
        return "\n".join(line.rstrip() for line in text.split("\n"))

    def _find_comment_index(self, line: str) -> int:
        """Find the index of # that starts a comment, not inside a string."""
        in_single = False
        in_double = False
        escaped = False
        for i, ch in enumerate(line):
            if escaped:
                escaped = False
                continue
            if ch == "\\":
                escaped = True
                continue
            if ch == '"' and not in_single:
                in_double = not in_double
            elif ch == "'" and not in_double:
                in_single = not in_single
            elif ch == "#" and not in_single and not in_double:
                return i
        return -1

    def get_stats(self) -> dict[str, Any]:
        """Get compressor statistics."""
        return self._stats.copy()
