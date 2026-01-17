# Contributing to GhostyStudio

Thank you for your interest in contributing to GhostyStudio! This document provides guidelines for contributing.

## Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/ghostystudio.git
   cd ghostystudio
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install in development mode**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Verify installation**
   ```bash
   pytest tests/ -v
   ruff check src/
   ```

## Code Style

We use [Ruff](https://docs.astral.sh/ruff/) for linting:

```bash
# Check for issues
ruff check src/

# Auto-fix issues
ruff check src/ --fix
```

### Guidelines

- **Line length**: 200 characters max
- **Type hints**: Use type hints for function signatures
- **Docstrings**: Use Google-style docstrings
- **Imports**: Sorted by ruff (isort rules)

## Testing

All new features should include tests:

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_base_agent.py -v

# Run with coverage
pytest tests/ --cov=ghostystudio
```

### Test Structure

- `tests/conftest.py` - Shared fixtures (Ollama mocks, sample data)
- `tests/test_*.py` - Test files organized by module

## Pull Request Process

1. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make changes** and ensure:
   - Tests pass: `pytest tests/ -v`
   - Lint passes: `ruff check src/`
   - New features have tests

3. **Commit with clear messages**
   ```
   feat: add support for new visual preset
   fix: correct scene count in kids mode
   docs: update README with usage examples
   ```

4. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

## Project Structure

```
ghostystudio/
├── src/ghostystudio/
│   ├── agents/          # AI agents (writer, director, etc.)
│   ├── config/          # Configuration and model settings
│   ├── core/            # Base classes (BaseAgent, KnowledgeBase)
│   ├── knowledge/       # Static knowledge (storytelling, cinematography)
│   ├── models/          # Pydantic data models
│   ├── output/          # Export functionality
│   ├── pipeline/        # Orchestration (ProductionPipeline)
│   └── cli.py           # Command-line interface
├── tests/               # Test files
├── docs/                # Documentation
└── scripts/             # Production scripts
```

## Adding a New Agent

1. Create `src/ghostystudio/agents/your_agent.py`
2. Inherit from `BaseAgent`
3. Implement:
   - `get_system_prompt()` - Agent instructions
   - `get_output_schema()` - Pydantic output model
   - `_build_user_prompt()` - User prompt construction
4. Add tests in `tests/test_your_agent.py`
5. Register in `ProducerAgent` if needed

## Knowledge Base

Static knowledge is in `src/ghostystudio/knowledge/`:

- `storytelling.py` - Narrative structures
- `cinematography.py` - Camera, lighting, composition
- `ltx2_specs.py` - LTX-2 prompting guidelines

To add new knowledge, update the relevant file and expose via `KnowledgeBase`.

## Questions?

Open an issue or discussion on GitHub.
