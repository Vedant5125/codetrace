
import json
import subprocess

from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


CLONE_TIMEOUT_SECONDS = 120
GITHUB_API_TIMEOUT_SECONDS = 10

MAX_REPOSITORY_SIZE_MB = 200
MAX_REPOSITORY_FILES = 20_000
MAX_FILE_SIZE_MB = 10


def check_git_installed() -> None:
    """Verify that Git is installed and accessible."""
    try:
        subprocess.run(
            ["git", "--version"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
    except (
        FileNotFoundError,
        subprocess.CalledProcessError,
        subprocess.TimeoutExpired,
    ) as exc:
        raise RuntimeError(
            "Git is not installed or is not accessible"
        ) from exc


def validate_github_url(repository_url: str) -> tuple[str, str]:
    """Validate an HTTPS GitHub repository URL and extract its owner and name."""
    try:
        parsed_url = urlsplit(repository_url)

        if (
            parsed_url.scheme != "https"
            or parsed_url.hostname != "github.com"
            or parsed_url.username is not None
            or parsed_url.password is not None
            or parsed_url.port is not None
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise ValueError

        path_parts = parsed_url.path.strip("/").split("/")

        if len(path_parts) != 2:
            raise ValueError

        owner, repository = path_parts

        if not owner or not repository:
            raise ValueError

        if repository.endswith(".git"):
            repository = repository[:-4]

        if not repository:
            raise ValueError

        return owner, repository

    except (ValueError, TypeError) as exc:
        raise RuntimeError(
            "Invalid GitHub repository URL. Provide a valid HTTPS GitHub repository URL."
        ) from exc


def check_repository_size(repository_url: str) -> None:
    """Check repository size using GitHub's repository metadata API."""
    owner, repository = validate_github_url(repository_url)

    api_url = f"https://api.github.com/repos/{owner}/{repository}"

    request = Request(
        api_url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "CodeTrace",
        },
    )

    try:
        with urlopen(
            request,
            timeout=GITHUB_API_TIMEOUT_SECONDS,
        ) as response:
            repository_data = json.loads(response.read())

    except HTTPError as exc:
        if exc.code == 404:
            raise RuntimeError(
                "GitHub repository not found or inaccessible"
            ) from exc

        if exc.code == 403:
            raise RuntimeError(
                "GitHub API rate limit exceeded or access denied"
            ) from exc

        raise RuntimeError(
            "Unable to retrieve GitHub repository metadata"
        ) from exc

    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            "Unable to verify repository size"
        ) from exc

    repository_size_kb = repository_data.get("size")

    if not isinstance(repository_size_kb, int) or isinstance(
        repository_size_kb, bool
    ) or repository_size_kb < 0:
        raise RuntimeError(
            "GitHub returned invalid repository size metadata"
        )

    maximum_size_kb = MAX_REPOSITORY_SIZE_MB * 1024

    if repository_size_kb > maximum_size_kb:
        raise RuntimeError(
            f"Repository exceeds the {MAX_REPOSITORY_SIZE_MB} MB size limit"
        )


def check_repository_file_count(repository_path: Path) -> int:
    """Count repository files while excluding Git metadata and symlinks."""
    file_count = sum(
        1
        for path in repository_path.rglob("*")
        if (
            not path.is_symlink()
            and path.is_file()
            and ".git" not in path.parts
        )
    )

    if file_count > MAX_REPOSITORY_FILES:
        raise RuntimeError(
            f"Repository exceeds the {MAX_REPOSITORY_FILES} file limit"
        )

    return file_count


def check_repository_file_sizes(repository_path: Path) -> None:
    """Reject repository files that exceed the individual size limit."""
    maximum_file_size = MAX_FILE_SIZE_MB * 1024 * 1024

    for path in repository_path.rglob("*"):
        if path.is_symlink() or not path.is_file() or ".git" in path.parts:
            continue

        if path.stat().st_size > maximum_file_size:
            raise RuntimeError(
                f"Repository contains a file exceeding "
                f"the {MAX_FILE_SIZE_MB} MB size limit"
            )


def clone_repository(repository_url: str, destination: Path) -> Path:
    """Clone a validated GitHub repository with limited Git history."""
    validate_github_url(repository_url)
    check_repository_size(repository_url)

    command = [
        "git",
        "clone",
        "--depth",
        "1",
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
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            "Repository cloning timed out"
        ) from exc

    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            "Failed to clone repository"
        ) from exc

    check_repository_file_count(destination)
    check_repository_file_sizes(destination)

    return destination
