#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# FUNCTIONS
# ==============================================================================

# ------------------------------------------------------------------------------
function check_project() (
    dir="$1"
    echo "=== Checking $dir"

    cd "$dir"
    echo "ruff check"
    uv run --with ruff ruff check --fix .
    echo "ruff format"
    uv run --with ruff ruff format .
    echo "mypy src"
    uv run --with mypy mypy src
    if [ -d "tests" ]; then
        uv run --with mypy mypy tests
        uv run --with pytest pytest
    fi
)

# ==============================================================================
# MAIN
# ==============================================================================

# ------------------------------------------------------------------------------
# Run from the directory as the repository root.
# ------------------------------------------------------------------------------
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

# ------------------------------------------------------------------------------
# Collect all of the python projects in the share repo.
# ------------------------------------------------------------------------------
mapfile -d '' -t python_projects < <(
  find . \
    -type d \( -name .git -o -name .venv \) -prune -o \
    -type f -name pyproject.toml -print0
)

# ------------------------------------------------------------------------------
# Run all our lints and checks on all the python projects.
# ------------------------------------------------------------------------------
for file in "${python_projects[@]}"; do
    check_project "$(dirname "$file")"
done
