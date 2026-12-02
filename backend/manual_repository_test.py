
from pathlib import Path

from app.services.analyzer_selection import (
    select_dependency_files,
    select_sast_files,
    select_secret_files,
)
from app.services.file_discovery import discover_analyzable_files
from app.services.repository import (
    check_git_installed,
    check_repository_file_count,
    check_repository_file_sizes,
    clone_repository,
)
from app.services.repository_language_profile import (
    build_language_profile,
)
from app.services.workspace import temporary_repository_workspace
from app.services.repository_file_profile import build_file_profile


# TEST_REPOSITORY_URL = "https://github.com/Vedant5125/Concord"
TEST_REPOSITORY_URL = "https://github.com/komodorio/helm-dashboard"


def test_file_discovery(workspace: Path) -> None:
    test_directory = workspace / "discovery_test"

    (test_directory / "src").mkdir(parents=True)
    (test_directory / "node_modules").mkdir()
    (test_directory / ".venv").mkdir()

    (test_directory / "src" / "main.py").write_text(
        "print('Hello')",
        encoding="utf-8",
    )
    (test_directory / "node_modules" / "package.js").write_text(
        "// dependency",
        encoding="utf-8",
    )
    (test_directory / ".venv" / "config.py").write_text(
        "# environment",
        encoding="utf-8",
    )

    discovered = list(discover_analyzable_files(test_directory))

    assert len(discovered) == 1
    assert discovered[0].name == "main.py"

    print("File discovery test passed!")


def test_secret_selection() -> None:
    test_files = [
        Path(".env"),
        Path(".env.local"),
        Path(".env.production"),
        Path(".env.example"),
        Path(".environment"),
        Path(".envoy"),
        Path("config.yaml"),
        Path("image.png"),
    ]

    selected_files = select_secret_files(test_files)
    selected_names = {path.name for path in selected_files}

    expected_names = {
        ".env",
        ".env.local",
        ".env.production",
        ".env.example",
        "config.yaml",
    }

    assert selected_names == expected_names

    print("Secret selection test passed!")


def test_repository_analysis(workspace: Path) -> None:
    destination = workspace / "repository"

    cloned_path = clone_repository(
        TEST_REPOSITORY_URL,
        destination,
    )

    analyzable_files = list(
        discover_analyzable_files(cloned_path)
    )

    assert analyzable_files

    sast_files = select_sast_files(analyzable_files)
    dependency_files = select_dependency_files(analyzable_files)
    secret_files = select_secret_files(analyzable_files)

    file_count = check_repository_file_count(cloned_path)
    check_repository_file_sizes(cloned_path)

    assert file_count > 0
    assert file_count >= len(analyzable_files)

    language_profile = build_language_profile(analyzable_files)
    file_profile = build_file_profile(analyzable_files)
    unknown_files = file_profile.get("unknown", [])

    print("\nUnknown files:")

    for file_path in unknown_files:
        print(file_path.relative_to(cloned_path))

    assert language_profile
    assert sum(
        len(files) for files in language_profile.values()
    ) == len(analyzable_files)

    print("\nRepository analysis test passed!")
    print("Total repository files:", file_count)
    print("Files eligible for analysis:", len(analyzable_files))
    print("SAST files:", len(sast_files))
    print("Dependency files:", len(dependency_files))
    print("Secret scanning files:", len(secret_files))

    print("\nRepository language profile:")

    for language, files in sorted(language_profile.items()):
        print(f"{language}: {len(files)} files")

    unsupported_files = language_profile.get("unsupported", [])

    print("\nUnsupported files:")

    for file_path in unsupported_files:
        print(file_path.relative_to(cloned_path))

    print("\nRepository file profile:")

    for category, files in sorted(file_profile.items()):
        print(f"{category}: {len(files)} files")

    assert sum(len(files) for files in file_profile.values()) == len(analyzable_files)


def main() -> None:
    try:
        check_git_installed()

        with temporary_repository_workspace() as workspace:
            test_file_discovery(workspace)
            test_secret_selection()
            test_repository_analysis(workspace)

        print("\nAll manual repository tests passed!")

    except (RuntimeError, AssertionError) as exc:
        print("\nRepository tests failed:", exc)
        raise


if __name__ == "__main__":
    main()
