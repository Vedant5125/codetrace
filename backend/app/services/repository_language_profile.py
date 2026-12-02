from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path

from app.services.language_detection import detect_language


def build_language_profile(
    files: Iterable[Path],
) -> dict[str, list[Path]]:
    """Group repository files by detected language."""
    language_profile: defaultdict[str, list[Path]] = defaultdict(list)

    for file_path in files:
        language = detect_language(file_path) or "unsupported"
        language_profile[language].append(file_path)

    return dict(language_profile)
