
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path

from app.services.file_classification import classify_file

def build_file_profile(
    files: Iterable[Path],
) -> dict[str, list[Path]]:
    """Group repository files by their classified file type."""
    file_profile: defaultdict[str, list[Path]] = defaultdict(list)

    for file_path in files:
        category = classify_file(file_path)
        file_profile[category].append(file_path)
        

    return dict(file_profile)