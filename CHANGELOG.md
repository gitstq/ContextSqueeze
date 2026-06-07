# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-06-07

### Added
- 🎉 Initial release of ContextSqueeze
- 🗜️ Three core compression algorithms:
  - **SmartCrusher** — JSON/structured data compression with intelligent truncation
  - **CodeCompressor** — AST-aware code compression supporting Python, JavaScript, TypeScript, Go, Rust, Java, C, C++
  - **TextCompressor** — Narrative summarization with sentence scoring
- 🔍 Auto-detection of content type (JSON / Code / Text)
- 📊 Token estimation and savings reporting
- 🖥️ Full CLI with multiple output formats (text / JSON / summary)
- 📈 Built-in benchmark tool for directory analysis
- 🧪 Comprehensive test suite with 95%+ coverage
- 📦 Zero external dependencies — pure Python 3.10+
- 🌍 Multi-language README (简体中文 / 繁體中文 / English)
