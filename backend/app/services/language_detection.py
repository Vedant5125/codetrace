from pathlib import Path


LANGUAGE_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".java": "java",
    ".go": "go",
    ".php": "php",
    ".rb": "ruby",
    ".rs": "rust",
    ".c": "c",
    ".cpp": "cpp",
    ".h": "c",
    ".hpp": "cpp",
    ".sql": "sql",
    ".prisma": "prisma",
}


SPECIAL_FILENAMES = {
    "dockerfile": "dockerfile",
    "makefile": "makefile",
    "pre-commit": "shell",
}


def detect_language(file_path: Path) -> str | None:
    """Detect a file's language using its extension or special filename."""
    filename = file_path.name.lower()

    if filename in SPECIAL_FILENAMES:
        return SPECIAL_FILENAMES[filename]

    return LANGUAGE_EXTENSIONS.get(file_path.suffix.lower())
