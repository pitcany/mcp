"""
Codebase navigation tools.

Provides file listing and snippet extraction for code exploration.
"""

from pathlib import Path
from typing import List, Optional

import config


def list_project_files(
    exts: Optional[List[str]] = None,
    max_files: int = 5000,
    root: Optional[str] = None
) -> List[str]:
    """
    List all project files matching extensions.

    Args:
        exts: List of extensions to include (e.g., [".py", ".ts", ".md"])
        max_files: Maximum number of files to return
        root: Root directory (defaults to PROJECT_ROOT)

    Returns:
        List of file paths relative to root

    Raises:
        ValueError: If root is invalid or too many files found
    """
    if exts is None:
        exts = [".py", ".ts", ".tsx", ".js", ".jsx", ".md", ".json", ".yaml", ".yml"]

    search_root = Path(root) if root else config.PROJECT_ROOT
    search_root = search_root.resolve()

    if not search_root.exists():
        raise ValueError(f"Root does not exist: {search_root}")

    if not search_root.is_dir():
        raise ValueError(f"Root is not a directory: {search_root}")

    files: List[str] = []

    for path in search_root.rglob("*"):
        if not path.is_file():
            continue

        # Skip hidden files and common ignore patterns
        if any(part.startswith('.') for part in path.parts):
            continue

        # Skip common ignore directories
        ignore_dirs = {'node_modules', '__pycache__', '.git', 'venv', '.venv', 'dist', 'build'}
        if any(part in ignore_dirs for part in path.parts):
            continue

        # Check extension
        if exts and path.suffix not in exts:
            continue

        files.append(str(path.relative_to(search_root)))

        if len(files) >= max_files:
            raise ValueError(
                f"Too many files found (>{max_files}). "
                f"Narrow your search with exts parameter."
            )

    return sorted(files)


def open_snippet(
    path: str,
    start: int = 1,
    end: int = 200,
    root: Optional[str] = None
) -> str:
    """
    Read a specific line range from a file.

    Args:
        path: File path (relative to root or absolute)
        start: Starting line number (1-indexed)
        end: Ending line number (inclusive)
        root: Root directory (defaults to PROJECT_ROOT)

    Returns:
        File content for specified line range with line numbers

    Raises:
        ValueError: If path is invalid or range is out of bounds
        FileNotFoundError: If file does not exist
    """
    search_root = Path(root) if root else config.PROJECT_ROOT
    file_path = search_root / path

    # Try as absolute if relative fails
    if not file_path.exists():
        file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if not file_path.is_file():
        raise ValueError(f"Not a file: {path}")

    # Resolve and check bounds
    file_path = file_path.resolve()

    # Check traversal protection
    if not config.ALLOW_OUTSIDE_PROJECT:
        if not str(file_path).startswith(str(config.PROJECT_ROOT)):
            raise ValueError(
                f"Access denied: {path} is outside project root. "
                f"Set ALLOW_OUTSIDE_PROJECT=true to allow."
            )

    # Validate line numbers
    if start < 1:
        raise ValueError("start must be >= 1")
    if end < start:
        raise ValueError("end must be >= start")

    # Read file
    try:
        lines = file_path.read_text(encoding='utf-8', errors='ignore').splitlines()
    except PermissionError:
        raise ValueError(f"Permission denied: {path}")

    # Check bounds
    if start > len(lines):
        raise ValueError(f"start line {start} exceeds file length {len(lines)}")

    # Extract range (convert to 0-indexed)
    snippet_lines = lines[start - 1:end]

    # Format with line numbers
    result = []
    for i, line in enumerate(snippet_lines, start=start):
        result.append(f"{i:4d} | {line}")

    return "\n".join(result)
