"""
Filesystem search and read tools.

Provides safe file search and reading with size limits and traversal protection.
"""

import os
from pathlib import Path
from typing import List, Optional

import config


def is_text_file(path: Path) -> bool:
    """Check if a file is likely text (simple heuristic)."""
    try:
        with open(path, 'rb') as f:
            chunk = f.read(8192)
            # Check for null bytes (common in binary files)
            if b'\x00' in chunk:
                return False
            # Try to decode as UTF-8
            chunk.decode('utf-8')
            return True
    except (UnicodeDecodeError, PermissionError, OSError):
        return False


def search_files(
    query: str,
    root: Optional[str] = None,
    exts: Optional[List[str]] = None
) -> List[str]:
    """
    Search for files matching query in filename or content.

    Args:
        query: Case-insensitive substring to search for
        root: Root directory to search (defaults to DOCS_DIR)
        exts: List of file extensions to search (e.g., [".md", ".txt", ".py"])

    Returns:
        List of matching file paths (relative to root)

    Raises:
        ValueError: If root path is invalid or outside allowed scope
    """
    if exts is None:
        exts = [".md", ".txt", ".py", ".ipynb", ".json", ".yaml", ".yml"]

    search_root = Path(root) if root else Path(config.DOCS_DIR)

    if not search_root.exists():
        raise ValueError(f"Search root does not exist: {search_root}")

    if not search_root.is_dir():
        raise ValueError(f"Search root is not a directory: {search_root}")

    # Resolve to absolute path for safety
    search_root = search_root.resolve()

    # Check traversal protection
    if not config.ALLOW_OUTSIDE_PROJECT:
        if not str(search_root).startswith(str(config.PROJECT_ROOT)):
            raise ValueError(
                f"Access denied: {search_root} is outside project root. "
                f"Set ALLOW_OUTSIDE_PROJECT=true to allow."
            )

    query_lower = query.lower()
    matches: List[str] = []

    for path in search_root.rglob("*"):
        if not path.is_file():
            continue

        # Check extension filter
        if exts and path.suffix not in exts:
            continue

        # Skip large files
        try:
            if path.stat().st_size > config.MAX_FILE_SIZE:
                continue
        except OSError:
            continue

        # Check filename match
        if query_lower in path.name.lower():
            matches.append(str(path.relative_to(search_root)))
            continue

        # Check content match (text files only)
        if is_text_file(path):
            try:
                content = path.read_text(encoding='utf-8', errors='ignore')
                if query_lower in content.lower():
                    matches.append(str(path.relative_to(search_root)))
            except (PermissionError, OSError):
                pass

    return sorted(matches)


def read_file(path: str, max_chars: int = config.MAX_CHARS) -> str:
    """
    Read a file and return its contents as text.

    Args:
        path: Absolute or relative file path
        max_chars: Maximum characters to return (default from config)

    Returns:
        File contents as string (truncated if longer than max_chars)

    Raises:
        ValueError: If path is invalid, binary, or access denied
        FileNotFoundError: If file does not exist
    """
    file_path = Path(path).resolve()

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if not file_path.is_file():
        raise ValueError(f"Not a file: {path}")

    # Check traversal protection
    if not config.ALLOW_OUTSIDE_PROJECT:
        if not str(file_path).startswith(str(config.PROJECT_ROOT)):
            raise ValueError(
                f"Access denied: {path} is outside project root. "
                f"Set ALLOW_OUTSIDE_PROJECT=true to allow."
            )

    # Check size
    size = file_path.stat().st_size
    if size > config.MAX_FILE_SIZE:
        raise ValueError(
            f"File too large: {size} bytes (max {config.MAX_FILE_SIZE}). "
            f"Use open_snippet for large files."
        )

    # Check if binary
    if not is_text_file(file_path):
        raise ValueError(f"File appears to be binary: {path}")

    # Read content
    try:
        content = file_path.read_text(encoding='utf-8', errors='ignore')
    except PermissionError:
        raise ValueError(f"Permission denied: {path}")

    # Truncate if needed
    if len(content) > max_chars:
        truncated = content[:max_chars]
        notice = f"\n\n[... truncated {len(content) - max_chars} characters ...]"
        return truncated + notice

    return content
