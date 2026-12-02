import os

from collections.abc import Iterator
from pathlib import Path


EXCLUDED_DIRECTORIES = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".next",
    "dist",
    "build",
    "coverage",
}


def discover_analyzable_files(repository_path: Path) -> Iterator[Path]:
    """Yield repository files while skipping excluded directories and symlinks."""
    for root, directories, filenames in os.walk(repository_path):
        directories[:] = [
            directory
            for directory in directories
            if directory not in EXCLUDED_DIRECTORIES
        ]

        for filename in filenames:
            file_path = Path(root) / filename

            if file_path.is_symlink():
                continue

            yield file_path
