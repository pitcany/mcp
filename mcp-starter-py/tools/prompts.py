"""
MCP prompts for common text operations.

These are exposed as named prompts that return message lists.
"""

from typing import Dict, List, Any


def summarize_prompt(text: str, bullets: int = 5) -> List[Dict[str, Any]]:
    """
    Generate a prompt for summarizing text.

    Args:
        text: Text to summarize
        bullets: Number of bullet points to generate

    Returns:
        List of message dicts for MCP prompt
    """
    return [
        {
            "role": "user",
            "content": {
                "type": "text",
                "text": f"""Summarize the following text in {bullets} concise bullet points:

{text}

Provide {bullets} key points that capture the essential information."""
            }
        }
    ]


def rewrite_prompt(text: str, style: str = "concise-professional") -> List[Dict[str, Any]]:
    """
    Generate a prompt for rewriting text in a specific style.

    Args:
        text: Text to rewrite
        style: Target style (e.g., "concise-professional", "technical", "casual")

    Returns:
        List of message dicts for MCP prompt
    """
    style_instructions = {
        "concise-professional": "Rewrite in a concise, professional style suitable for business communication.",
        "technical": "Rewrite in a technical style with precise terminology and clear structure.",
        "casual": "Rewrite in a casual, friendly tone while maintaining clarity.",
        "concise-technical": "Rewrite in a concise technical style, removing unnecessary words.",
    }

    instruction = style_instructions.get(
        style,
        f"Rewrite in a '{style}' style."
    )

    return [
        {
            "role": "user",
            "content": {
                "type": "text",
                "text": f"""{instruction}

Original text:
{text}

Provide the rewritten version."""
            }
        }
    ]
