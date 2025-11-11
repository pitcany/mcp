"""
Restricted shell command runner.

Provides safe execution of allowlisted shell commands only.
"""

import subprocess
from typing import List, Dict, Any, Optional

import config


def run(cmd: str, args: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Run an allowlisted shell command.

    Args:
        cmd: Command name (must be in ALLOWED_CMDS)
        args: List of arguments to pass to command

    Returns:
        Dict with keys: code (int), stdout (str), stderr (str)

    Raises:
        ValueError: If command is not allowed
    """
    if args is None:
        args = []

    # Check allowlist
    if cmd not in config.ALLOWED_CMDS:
        raise ValueError(
            f"Command '{cmd}' is not allowed. "
            f"Allowed commands: {', '.join(config.ALLOWED_CMDS)}. "
            f"Set ALLOWED_CMDS environment variable to modify."
        )

    # Build command list
    cmd_list = [cmd] + args

    try:
        # Run with timeout
        result = subprocess.run(
            cmd_list,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(config.PROJECT_ROOT)
        )

        return {
            "code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    except subprocess.TimeoutExpired:
        raise ValueError(f"Command timed out after 30s: {cmd}")
    except FileNotFoundError:
        raise ValueError(f"Command not found: {cmd}")
    except Exception as e:
        raise ValueError(f"Command failed: {str(e)}")
