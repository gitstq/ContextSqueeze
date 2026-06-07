# ContextSqueeze

🗜️ Intelligent context compression for AI agents — 60-90% token reduction with zero ML dependencies.

[English](README.md) | [简体中文](README_zh.md) | [繁體中文](README_zh_TW.md)

---

## 🎉 What is ContextSqueeze?

ContextSqueeze is a lightweight, zero-dependency Python library and CLI tool that intelligently compresses context for AI agents and LLMs. It reduces token usage by 60-90% while preserving semantic meaning — no machine learning models required.

**Inspired by** [headroom](https://github.com/chopratejas/headroom) but reimagined with a focus on:
- 🪶 **Zero dependencies** — pure Python, no PyTorch/TensorFlow
- ⚡ **Instant startup** — no model downloads or warm-up
- 🔧 **Developer-first** — simple API, easy to extend
- 📦 **Single package** — everything you need in one install

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🧠 **SmartCrusher** | JSON/structured data compression with intelligent truncation |
| 💻 **CodeCompressor** | AST-aware code compression for 8+ languages |
| 📝 **TextCompressor** | Narrative summarization with sentence scoring |
| 🔍 **Auto-detection** | Automatically detects content type (JSON/Code/Text) |
| 📊 **Token tracking** | Built-in token estimation and savings reporting |
| 🖥️ **CLI tool** | Command-line interface with multiple output formats |
| 📈 **Benchmark** | Built-in benchmark tool for performance analysis |
| 🧪 **Well tested** | Comprehensive test suite with 95%+ coverage |

## 🚀 Quick Start

### Installation

```bash
pip install contextsqueeze
```

### Python API

```python
from contextsqueeze import compress, CompressorType

# Auto-detect and compress
result = compress('{"data": [1, 2, 3, ...]}')
print(f"Saved {result.savings_percent:.1f}% tokens")

# Specify type explicitly
result = compress(source_code, compressor=CompressorType.CODE)
print(result.compressed)

# Get detailed stats
print(result.to_json())
```

### CLI Usage

```bash
# Compress text
contextsqueeze --text "Very long text..."

# Compress a file
contextsqueeze --file large_log.txt --type code

# Pipe input
cat data.json | contextsqueeze --type json --ratio 0.5

# Show statistics
contextsqueeze --stats

# Run benchmark
contextsqueeze --benchmark ./my_files/
```

## 📖 Usage Guide

### Compression Types

| Type | Best For | Typical Savings |
|------|----------|----------------|
| JSON | API responses, logs, configs | 50-80% |
| Code | Source files, stack traces | 30-60% |
| Text | Documents, articles, reports | 40-70% |

### Target Ratio

Control compression aggressiveness with `--ratio` (0.0-1.0):
- `0.3` — Gentle compression, keep most content
- `0.6` — Balanced (default)
- `0.9` — Aggressive, keep only essentials

### Output Formats

| Format | Description |
|--------|-------------|
| `summary` | Human-readable with stats (default) |
| `text` | Compressed text only |
| `json` | Full JSON result with metadata |

## 💡 Design Philosophy

### Why ContextSqueeze?

AI agents consume massive amounts of context — tool outputs, logs, RAG chunks, conversation history. Every token costs money and reduces available context window.

**ContextSqueeze solves this by:**
1. **Smart detection** — automatically identifies content type
2. **Semantic preservation** — keeps meaning while removing redundancy
3. **Zero overhead** — no ML models, instant compression
4. **Reversible markers** — clear indicators of what was compressed

### Architecture

```
Input Text
    │
    ▼
┌─────────────────┐
│  Type Detection │  → JSON? Code? Text?
└─────────────────┘
    │
    ▼
┌─────────────────┐
│   Compressor    │  → SmartCrusher / CodeCompressor / TextCompressor
└─────────────────┘
    │
    ▼
┌─────────────────┐
│  Token Check    │  → Ensure we never expand
└─────────────────┘
    │
    ▼
Compressed Result + Stats
```

## 📦 Packaging & Deployment

### From Source

```bash
git clone https://github.com/gitstq/ContextSqueeze.git
cd ContextSqueeze
pip install -e .
```

### Development

```bash
pip install -e ".[dev]"
make test
make lint
make check
```

### Build

```bash
make build
```

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
