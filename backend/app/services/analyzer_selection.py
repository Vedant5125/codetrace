
from collections.abc import Iterable
from pathlib import Path


# Static Application Security Testing: source-code files.
SAST_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".php",
    ".rb",
    ".cs",
    ".cpp",
    ".c",
    ".h",
    ".hpp",
}


# Files that may contain exposed credentials or secrets.
SECRET_SCAN_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".php",
    ".rb",
    ".cs",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".xml",
    ".md",
    ".txt",
}


# Dependency manifests and lockfiles supported initially.
DEPENDENCY_FILES = {
    "package.json",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "requirements.txt",
    "pyproject.toml",
    "poetry.lock",
    "pipfile",
    "pipfile.lock",
    "go.mod",
    "go.sum",
    "cargo.toml",
    "cargo.lock",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
}


def select_sast_files(files: Iterable[Path]) -> list[Path]:
    return [
        file_path
        for file_path in files
        if file_path.suffix.lower() in SAST_EXTENSIONS
    ]


def select_dependency_files(files: Iterable[Path]) -> list[Path]:
    return [
        file_path
        for file_path in files
        if file_path.name.lower() in DEPENDENCY_FILES
    ]


def select_secret_files(files: Iterable[Path]) -> list[Path]:
    return [
        file_path
        for file_path in files
        if (
            file_path.suffix.lower() in SECRET_SCAN_EXTENSIONS
            or file_path.name.lower() == ".env"
            or file_path.name.lower().startswith(".env.")
        )
    ]
