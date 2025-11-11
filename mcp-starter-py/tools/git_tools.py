"""
Git assistant tools (read-only).

Provides safe read-only access to git repository information.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional

import git

import config


def _get_repo(repo_path: Optional[str] = None) -> git.Repo:
    """Get git repository object."""
    path = Path(repo_path) if repo_path else config.PROJECT_ROOT
    try:
        return git.Repo(path, search_parent_directories=True)
    except git.InvalidGitRepositoryError:
        raise ValueError(f"Not a git repository: {path}")
    except git.GitCommandError as e:
        raise ValueError(f"Git error: {str(e)}")


def git_status(repo_path: Optional[str] = None) -> str:
    """
    Get git status for repository.

    Args:
        repo_path: Path to repository (defaults to PROJECT_ROOT)

    Returns:
        Human-readable status string

    Raises:
        ValueError: If not a valid git repository
    """
    repo = _get_repo(repo_path)

    # Build status message
    status_parts = []

    # Current branch
    try:
        branch = repo.active_branch.name
        status_parts.append(f"Branch: {branch}")
    except TypeError:
        status_parts.append("Branch: (detached HEAD)")

    # Untracked files
    untracked = repo.untracked_files
    if untracked:
        status_parts.append(f"\nUntracked files ({len(untracked)}):")
        for file in untracked[:10]:  # Limit to 10
            status_parts.append(f"  {file}")
        if len(untracked) > 10:
            status_parts.append(f"  ... and {len(untracked) - 10} more")

    # Modified files
    changed = [item.a_path for item in repo.index.diff(None)]
    if changed:
        status_parts.append(f"\nModified files ({len(changed)}):")
        for file in changed[:10]:
            status_parts.append(f"  {file}")
        if len(changed) > 10:
            status_parts.append(f"  ... and {len(changed) - 10} more")

    # Staged files
    staged = [item.a_path for item in repo.index.diff("HEAD")]
    if staged:
        status_parts.append(f"\nStaged files ({len(staged)}):")
        for file in staged[:10]:
            status_parts.append(f"  {file}")
        if len(staged) > 10:
            status_parts.append(f"  ... and {len(staged) - 10} more")

    if not untracked and not changed and not staged:
        status_parts.append("\nWorking tree clean")

    return "\n".join(status_parts)


def git_diff(
    path: Optional[str] = None,
    context: int = 3,
    repo_path: Optional[str] = None
) -> str:
    """
    Get git diff output.

    Args:
        path: Optional file path to diff (None for all changes)
        context: Number of context lines
        repo_path: Path to repository (defaults to PROJECT_ROOT)

    Returns:
        Unified diff string

    Raises:
        ValueError: If not a valid git repository
    """
    repo = _get_repo(repo_path)

    try:
        if path:
            diff = repo.git.diff(path, unified=context)
        else:
            diff = repo.git.diff(unified=context)

        if not diff:
            return "(no changes)"

        return diff
    except git.GitCommandError as e:
        raise ValueError(f"Git diff failed: {str(e)}")


def git_log(n: int = 10, repo_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get recent commit history.

    Args:
        n: Number of commits to retrieve
        repo_path: Path to repository (defaults to PROJECT_ROOT)

    Returns:
        List of commit dicts with keys: hash, author, date, subject

    Raises:
        ValueError: If not a valid git repository
    """
    repo = _get_repo(repo_path)

    commits = []
    try:
        for commit in repo.iter_commits(max_count=n):
            commits.append({
                "hash": commit.hexsha[:8],
                "author": str(commit.author),
                "date": commit.committed_datetime.isoformat(),
                "subject": commit.summary,
            })
    except git.GitCommandError as e:
        raise ValueError(f"Git log failed: {str(e)}")

    return commits
