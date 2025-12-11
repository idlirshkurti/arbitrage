# Build script for Windows PowerShell
# Alternative to justfile for those without just installed

param(
    [string]$Command = "help"
)

function Show-Help {
    Write-Host "Available commands:"
    Write-Host "  .\build.ps1 install       - Install all dependencies"
    Write-Host "  .\build.ps1 check         - Run all checks (lint + typecheck)"
    Write-Host "  .\build.ps1 lint          - Run ruff linter"
    Write-Host "  .\build.ps1 lint-fix      - Run ruff linter and fix issues"
    Write-Host "  .\build.ps1 format        - Format code with ruff"
    Write-Host "  .\build.ps1 format-check  - Check formatting without changes"
    Write-Host "  .\build.ps1 typecheck     - Run mypy type checker"
    Write-Host "  .\build.ps1 all           - Format, lint, and typecheck"
    Write-Host "  .\build.ps1 run           - Run the main demo script"
    Write-Host "  .\build.ps1 clean         - Clean Python cache files"
}

function Install-Deps {
    Write-Host "Installing dependencies..."
    uv sync
}

function Run-Lint {
    Write-Host "Running ruff linter..."
    uv run ruff check .
}

function Run-LintFix {
    Write-Host "Running ruff linter with fixes..."
    uv run ruff check --fix .
}

function Run-Format {
    Write-Host "Formatting code..."
    uv run ruff format .
}

function Run-FormatCheck {
    Write-Host "Checking code formatting..."
    uv run ruff format --check .
}

function Run-Typecheck {
    Write-Host "Running mypy type checker..."
    uv run mypy arbitrage_opt
}

function Run-Check {
    Write-Host "Running all checks..."
    Run-Lint
    Run-Typecheck
}

function Run-All {
    Write-Host "Running format, lint, and typecheck..."
    Run-Format
    Run-Lint
    Run-Typecheck
    Write-Host "`n[OK] All checks passed!"
}

function Run-Main {
    Write-Host "Running main demo script..."
    uv run main.py
}

function Clean-Cache {
    Write-Host "Cleaning Python cache files..."
    Get-ChildItem -Path . -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
    Get-ChildItem -Path . -Recurse -File -Filter "*.pyc" | Remove-Item -Force
    Get-ChildItem -Path . -Recurse -File -Filter "*.pyo" | Remove-Item -Force
    Get-ChildItem -Path . -Recurse -Directory -Filter "*.egg-info" | Remove-Item -Recurse -Force
    Write-Host "Cache cleaned!"
}

switch ($Command.ToLower()) {
    "help" { Show-Help }
    "install" { Install-Deps }
    "check" { Run-Check }
    "lint" { Run-Lint }
    "lint-fix" { Run-LintFix }
    "format" { Run-Format }
    "format-check" { Run-FormatCheck }
    "typecheck" { Run-Typecheck }
    "all" { Run-All }
    "run" { Run-Main }
    "clean" { Clean-Cache }
    default {
        Write-Host "Unknown command: $Command"
        Write-Host ""
        Show-Help
        exit 1
    }
}
