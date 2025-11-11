"""
HTTP fetcher with domain allowlist.

Provides safe HTTP GET requests with domain restrictions.
"""

from typing import Any, Dict
from urllib.parse import urlparse

import httpx

import config


def fetch(url: str, timeout_s: int = config.HTTP_TIMEOUT) -> Dict[str, Any]:
    """
    Fetch a URL and return response details.

    Args:
        url: URL to fetch (must be in ALLOWED_DOMAINS)
        timeout_s: Request timeout in seconds

    Returns:
        Dict with keys: status (int), headers (dict), text (str)

    Raises:
        ValueError: If domain is not allowed
        httpx.HTTPError: On network/HTTP errors
    """
    parsed = urlparse(url)
    domain = parsed.netloc.lower()

    # Remove port for comparison
    if ':' in domain:
        domain = domain.split(':')[0]

    # Check allowlist
    if not config.ALLOWED_DOMAINS:
        raise ValueError(
            "No domains are allowed. Set ALLOWED_DOMAINS environment variable."
        )

    allowed = False
    for allowed_domain in config.ALLOWED_DOMAINS:
        allowed_lower = allowed_domain.lower()
        if domain == allowed_lower or domain.endswith('.' + allowed_lower):
            allowed = True
            break

    if not allowed:
        raise ValueError(
            f"Domain '{domain}' is not in allowlist. "
            f"Allowed: {', '.join(config.ALLOWED_DOMAINS)}"
        )

    # Perform request
    try:
        response = httpx.get(url, timeout=timeout_s, follow_redirects=True)
        return {
            "status": response.status_code,
            "headers": dict(response.headers),
            "text": response.text,
        }
    except httpx.TimeoutException:
        raise ValueError(f"Request timed out after {timeout_s}s")
    except httpx.RequestError as e:
        raise ValueError(f"Request failed: {str(e)}")
