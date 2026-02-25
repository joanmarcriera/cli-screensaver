# Contributing to Terminal Screensaver

First off, thank you for considering contributing to Terminal Screensaver! It's people like you that make it a great tool.

## How Can I Contribute?

### Reporting Bugs
- Use the GitHub issue tracker to report bugs.
- Describe the expected behavior and the actual behavior.
- Include details about your terminal emulator and operating system.

### Suggesting Enhancements
- Check the [BACKLOG.md](BACKLOG.md) to see if it's already planned.
- Open an issue with the "enhancement" label.

### Pull Requests
1. Fork the repo and create your branch from `main`.
2. If you've added code that should be tested, add tests.
3. If you've changed APIs, update the documentation.
4. Ensure the test suite passes (`python3 -m pytest`).
5. Make sure your code follows the project's style (run `ruff check .`).

## Development Setup

We use `pyproject.toml` for dependency management. To set up your development environment:

```bash
# Install development dependencies
pip install -e ".[dev]"
```

### Running Tests
```bash
python3 -m pytest
```

### Linting and Type Checking
```bash
ruff check .
mypy .
```

## Coding Conventions
- Use type hints for all function signatures.
- Write descriptive docstrings for classes and methods.
- Follow PEP 8 (enforced by Ruff).
