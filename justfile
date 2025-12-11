# Justfile for arbitrage_opt project

# Default recipe to display available commands
default:
    @just --list

# Install all dependencies
install:
    uv sync

# Run all checks (lint + type check)
check: lint typecheck

# Run ruff linter
lint:
    uv run ruff check .

# Run ruff linter and fix auto-fixable issues
lint-fix:
    uv run ruff check --fix .

# Format code with ruff
format:
    uv run ruff format .

# Check formatting without making changes
format-check:
    uv run ruff format --check .

# Run mypy type checker
typecheck:
    uv run mypy arbitrage_opt

# Run mypy on specific file
typecheck-file file:
    uv run mypy {{file}}

# Run all checks and formatting
all: format lint typecheck
    @echo "✓ All checks passed!"

# Clean Python cache files
clean:
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete 2>/dev/null || true
    find . -type f -name "*.pyo" -delete 2>/dev/null || true
    find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

# Run the main demo script
run:
    uv run main.py

# Run with specific sport
run-sport sport:
    uv run python -c "from arbitrage_opt import OddsAPIClient; client = OddsAPIClient(); odds = client.get_odds(sport='{{sport}}'); print(f'Found {odds.total} events')"
