"""Tests for CLI module."""

import subprocess
import sys
from pathlib import Path

import pytest


class TestCLI:
    """Test command-line interface."""

    def test_version(self) -> None:
        """Test --version flag."""
        result = subprocess.run(
            [sys.executable, "-m", "contextsqueeze", "--version"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "1.0.0" in result.stdout

    def test_stats(self) -> None:
        """Test --stats flag."""
        result = subprocess.run(
            [sys.executable, "-m", "contextsqueeze", "--stats"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "Statistics" in result.stdout

    def test_compress_text(self) -> None:
        """Test compressing text via CLI."""
        result = subprocess.run(
            [
                sys.executable, "-m", "contextsqueeze",
                "--text", "Hello world. " * 50,
                "--format", "json",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "savings" in result.stdout

    def test_compress_json_type(self) -> None:
        """Test JSON type compression."""
        result = subprocess.run(
            [
                sys.executable, "-m", "contextsqueeze",
                "--text", '{"items": [1, 2, 3, 4, 5]}',
                "--type", "json",
                "--quiet",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "items" in result.stdout

    def test_invalid_file(self) -> None:
        """Test error on invalid file."""
        result = subprocess.run(
            [
                sys.executable, "-m", "contextsqueeze",
                "--file", "/nonexistent/file.txt",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 1
        assert "not found" in result.stderr.lower() or "Error" in result.stderr
