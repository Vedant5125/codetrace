
import os
import shutil
import stat
import tempfile

from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path


def create_repository_workspace() -> Path:
    """Create a unique temporary workspace for repository processing."""
    return Path(tempfile.mkdtemp(prefix="codetrace-"))


def cleanup_repository_workspace(workspace: Path) -> None:
    """Remove a temporary repository workspace, including read-only files."""

    def handle_remove_error(function, path, exc) -> None:
        try:
            os.chmod(path, stat.S_IWRITE)
            function(path)
        except OSError:
            raise exc

    if workspace.exists():
        shutil.rmtree(
            workspace,
            onexc=handle_remove_error,
        )


@contextmanager
def temporary_repository_workspace() -> Generator[Path, None, None]:
    """Create a temporary workspace and clean it up after use."""
    workspace = create_repository_workspace()

    try:
        yield workspace
    finally:
        cleanup_repository_workspace(workspace)
