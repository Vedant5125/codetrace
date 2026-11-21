import subprocess
import tempfile
from pathlib import Path

CLONE_TIMEOUT_SECONDS = 120

def check_git_installed() -> None:
    try:
        subprocess.run(
            ["git", "--version"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        raise RuntimeError("Git is not installed or is not accessible")



def create_repository_workspace() -> Path:
    return Path(tempfile.mkdtemp(prefix="codetrace-"))



def clone_repository(repository_url: str, destination: Path) -> Path:
    command = [
        "git",
        "clone",
        "--depth", "1",
        "--no-tags",
        "--single-branch",
        repository_url,
        str(destination),
    ]

    try:
        subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=CLONE_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("Repository cloning timed out")
    except subprocess.CalledProcessError as exc:
        raise RuntimeError("Failed to clone repository") from exc

    return destination