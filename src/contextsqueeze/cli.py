"""Command-line interface for ContextSqueeze."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from contextsqueeze.core import CompressorType, ContextSqueeze, compress


def _create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        prog="contextsqueeze",
        description="🗜️ ContextSqueeze — Intelligent context compression for AI agents",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  contextsqueeze --text "Very long text to compress..."
  contextsqueeze --file large_log.txt --type code
  cat data.json | contextsqueeze --type json --ratio 0.5
  contextsqueeze --stats
  contextsqueeze --benchmark tests/fixtures/
        """,
    )

    parser.add_argument(
        "--version", action="version", version="%(prog)s 1.0.0"
    )

    # Input options
    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument(
        "--text", "-t", type=str, help="Text to compress"
    )
    input_group.add_argument(
        "--file", "-f", type=str, help="File to compress"
    )
    input_group.add_argument(
        "--stats", action="store_true", help="Show compressor statistics"
    )
    input_group.add_argument(
        "--benchmark", type=str, metavar="DIR", help="Run benchmark on directory"
    )

    # Compression options
    parser.add_argument(
        "--type",
        choices=["auto", "json", "code", "text"],
        default="auto",
        help="Content type (default: auto-detect)",
    )
    parser.add_argument(
        "--ratio",
        "-r",
        type=float,
        default=None,
        help="Target compression ratio 0.0-1.0 (default: 0.6)",
    )

    # Output options
    parser.add_argument(
        "--output", "-o", type=str, help="Output file (default: stdout)"
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "summary"],
        default="summary",
        help="Output format (default: summary)",
    )
    parser.add_argument(
        "--quiet", "-q", action="store_true", help="Only output compressed text"
    )

    return parser


def _read_input(args: argparse.Namespace) -> str:
    """Read input from various sources."""
    if args.text:
        return args.text

    if args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"Error: File not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        return path.read_text(encoding="utf-8")

    # Read from stdin
    if not sys.stdin.isatty():
        return sys.stdin.read()

    print("Error: No input provided. Use --text, --file, or pipe input.", file=sys.stderr)
    sys.exit(1)


def _compressor_type_from_string(s: str) -> CompressorType:
    """Convert string to CompressorType."""
    mapping = {
        "auto": CompressorType.AUTO,
        "json": CompressorType.JSON,
        "code": CompressorType.CODE,
        "text": CompressorType.TEXT,
    }
    return mapping.get(s, CompressorType.AUTO)


def _format_output(result: Any, fmt: str, quiet: bool) -> str:
    """Format output."""
    if quiet:
        return result.compressed

    if fmt == "text":
        return result.compressed

    if fmt == "json":
        return result.to_json()

    # summary format
    lines = [
        "🗜️  ContextSqueeze Result",
        "=" * 40,
        f"Compressor:     {result.compressor_used.name}",
        f"Original:       {result.original_tokens:,} tokens",
        f"Compressed:     {result.compressed_tokens:,} tokens",
        f"Savings:        {result.savings:,} tokens ({result.savings_percent:.1f}%)",
        "-" * 40,
        "",
        result.compressed,
    ]
    return "\n".join(lines)


def _show_stats() -> None:
    """Show compressor statistics."""
    squeeze = ContextSqueeze()
    stats = squeeze.get_stats()

    print("📊 ContextSqueeze Statistics")
    print("=" * 40)
    print(f"Version:        {stats['version']}")
    print("")
    for name, compressor_stats in stats["compressors"].items():
        print(f"  {name.capitalize()}:")
        print(f"    Calls:      {compressor_stats['calls']}")
        print(f"    Bytes saved: {compressor_stats['bytes_saved']:,}")
    print("")
    print("✅ All compressors ready")


def _run_benchmark(directory: str) -> None:
    """Run benchmark on a directory of files."""
    import time

    path = Path(directory)
    if not path.exists() or not path.is_dir():
        print(f"Error: Directory not found: {directory}", file=sys.stderr)
        sys.exit(1)

    squeeze = ContextSqueeze()
    results: list[dict[str, Any]] = []

    print(f"🔬 Running benchmark on: {directory}")
    print("=" * 60)

    for file_path in path.rglob("*"):
        if not file_path.is_file():
            continue
        if file_path.stat().st_size > 1024 * 1024:  # Skip files > 1MB
            continue

        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except (UnicodeDecodeError, OSError):
            continue

        if len(content) < 100:
            continue

        start = time.perf_counter()
        result = squeeze.compress(content)
        elapsed = time.perf_counter() - start

        results.append({
            "file": str(file_path.relative_to(path)),
            "type": result.compressor_used.name,
            "original_tokens": result.original_tokens,
            "compressed_tokens": result.compressed_tokens,
            "savings_percent": result.savings_percent,
            "time_ms": round(elapsed * 1000, 2),
        })

    if not results:
        print("No valid files found for benchmarking.")
        return

    # Summary
    avg_savings = sum(r["savings_percent"] for r in results) / len(results)
    avg_time = sum(r["time_ms"] for r in results) / len(results)
    total_original = sum(r["original_tokens"] for r in results)
    total_compressed = sum(r["compressed_tokens"] for r in results)

    print(f"\n📈 Benchmark Results ({len(results)} files)")
    print("-" * 60)
    print(f"Average savings:    {avg_savings:.1f}%")
    print(f"Average time:       {avg_time:.2f}ms")
    print(f"Total original:     {total_original:,} tokens")
    print(f"Total compressed:   {total_compressed:,} tokens")
    print(f"Total saved:        {total_original - total_compressed:,} tokens")
    print("")

    # Per-type breakdown
    type_stats: dict[str, dict[str, Any]] = {}
    for r in results:
        t = r["type"]
        if t not in type_stats:
            type_stats[t] = {"count": 0, "savings": 0.0}
        type_stats[t]["count"] += 1
        type_stats[t]["savings"] += r["savings_percent"]

    print("Per-type breakdown:")
    for t, s in sorted(type_stats.items(), key=lambda x: x[1]["count"], reverse=True):
        avg = s["savings"] / s["count"]
        print(f"  {t:12s}: {s['count']:3d} files, {avg:.1f}% avg savings")


def main() -> None:
    """Main entry point."""
    parser = _create_parser()
    args = parser.parse_args()

    if args.stats:
        _show_stats()
        return

    if args.benchmark:
        _run_benchmark(args.benchmark)
        return

    # Normal compression flow
    text = _read_input(args)
    compressor = _compressor_type_from_string(args.type)

    result = compress(text, compressor=compressor, target_ratio=args.ratio)

    output = _format_output(result, args.format, args.quiet)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
