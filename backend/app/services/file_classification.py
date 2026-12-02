from pathlib import Path
from app.services.language_detection import detect_language


SPECIAL_FILENAMES = {
    ".gitignore": "configuration",
    ".dockerignore": "configuration",
    "dockerfile": "configuration",
    "makefile": "build_configuration",
    "package.json": "dependency_manifest",
    "package-lock.json": "dependency_lockfile",
    "yarn.lock": "dependency_lockfile",
    "pnpm-lock.yaml": "dependency_lockfile",
    "poetry.lock": "dependency_lockfile",
    "cargo.lock": "dependency_lockfile",
    "go.sum": "dependency_lockfile",
    "schema.prisma": "database_schema",
    "go.mod": "dependency_manifest",
    "license": "legal_document",
    ".npmrc": "configuration",
    ".prettierignore": "configuration",
    ".helmignore": "configuration",
    "pre-commit": "source_code",
}


FILE_EXTENSIONS = {
    ".json": "configuration",
    ".yaml": "configuration",
    ".yml": "configuration",
    ".toml": "configuration",
    ".ini": "configuration",
    ".cfg": "configuration",
    ".conf": "configuration",
    ".xml": "configuration",
    ".sql": "database_code",
    ".md": "documentation",
    ".txt": "text",
    ".sh": "source_code",
    ".html": "markup",
    ".css": "stylesheet",
    ".svg": "image_asset",
    ".png": "image_asset",
    ".mdx": "documentation",
    ".tpl": "template",
}


def classify_file(file_path: Path) -> str:
    filename = file_path.name.lower()

    if filename == ".env" or filename.startswith(".env."):
        return "configuration"

    if filename in SPECIAL_FILENAMES:
        return SPECIAL_FILENAMES[filename]

    if file_path.suffix.lower() == ".sql":
        return "database_code"

    if detect_language(file_path) is not None:
        return "source_code"

    return FILE_EXTENSIONS.get(file_path.suffix.lower(), "unknown")
