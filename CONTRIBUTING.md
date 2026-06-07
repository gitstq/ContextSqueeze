# Contributing to ContextSqueeze

Thank you for your interest in contributing to ContextSqueeze! 🎉

## How to Contribute

### Reporting Bugs

- Check if the bug has already been reported in [Issues](https://github.com/gitstq/ContextSqueeze/issues)
- Open a new issue with:
  - Clear title and description
  - Steps to reproduce
  - Expected vs actual behavior
  - Your environment (OS, Python version)

### Suggesting Features

- Open an issue with the `enhancement` label
- Describe the feature and its use case
- Explain why it would be useful

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Make your changes
4. Run tests (`make test`)
5. Run linting (`make lint`)
6. Commit with [Conventional Commits](https://www.conventionalcommits.org/)
7. Push and open a Pull Request

### Commit Message Format

```
feat: add new compression algorithm
fix: resolve token estimation bug
docs: update README examples
refactor: simplify JSON compressor logic
test: add edge case tests
```

## Development Setup

```bash
git clone https://github.com/gitstq/ContextSqueeze.git
cd ContextSqueeze
make install-dev
```

## Code Style

- Follow PEP 8
- Use type hints
- Add docstrings to public functions
- Keep functions focused and small

## Testing

```bash
make test        # Run all tests
make test-cov    # Run with coverage report
make benchmark   # Run performance benchmark
```

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
