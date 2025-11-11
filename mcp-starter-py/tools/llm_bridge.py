"""
Local LLM bridge for Ollama and LM Studio.

Provides unified interface to local LLM providers.
"""

from typing import Any, Dict

import httpx

import config


def llm_generate(
    provider: str,
    model: str,
    prompt: str,
    max_tokens: int = 512,
    temperature: float = 0.7
) -> str:
    """
    Generate text using a local LLM provider.

    Args:
        provider: "ollama" or "lmstudio"
        model: Model name (e.g., "llama3.2", "gpt-3.5-turbo")
        prompt: Input prompt
        max_tokens: Maximum tokens to generate
        temperature: Sampling temperature (0.0-2.0)

    Returns:
        Generated text response

    Raises:
        ValueError: If provider is invalid or endpoint unreachable
    """
    provider = provider.lower()

    if provider == "ollama":
        return _ollama_generate(model, prompt, max_tokens, temperature)
    elif provider == "lmstudio":
        return _lmstudio_generate(model, prompt, max_tokens, temperature)
    else:
        raise ValueError(
            f"Unknown provider '{provider}'. Supported: 'ollama', 'lmstudio'"
        )


def _ollama_generate(
    model: str,
    prompt: str,
    max_tokens: int,
    temperature: float
) -> str:
    """Generate using Ollama API."""
    url = f"{config.OLLAMA_BASE_URL}/api/generate"

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": max_tokens,
            "temperature": temperature,
        }
    }

    try:
        response = httpx.post(url, json=payload, timeout=60.0)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "")
    except httpx.ConnectError:
        raise ValueError(
            f"Cannot connect to Ollama at {config.OLLAMA_BASE_URL}. "
            f"Is Ollama running?"
        )
    except httpx.TimeoutException:
        raise ValueError("Ollama request timed out")
    except httpx.HTTPStatusError as e:
        raise ValueError(f"Ollama error: {e.response.status_code} - {e.response.text}")
    except Exception as e:
        raise ValueError(f"Ollama request failed: {str(e)}")


def _lmstudio_generate(
    model: str,
    prompt: str,
    max_tokens: int,
    temperature: float
) -> str:
    """Generate using LM Studio OpenAI-compatible API."""
    url = f"{config.LMSTUDIO_BASE_URL}/v1/chat/completions"

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False
    }

    try:
        response = httpx.post(url, json=payload, timeout=60.0)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except httpx.ConnectError:
        raise ValueError(
            f"Cannot connect to LM Studio at {config.LMSTUDIO_BASE_URL}. "
            f"Is LM Studio running?"
        )
    except httpx.TimeoutException:
        raise ValueError("LM Studio request timed out")
    except httpx.HTTPStatusError as e:
        raise ValueError(f"LM Studio error: {e.response.status_code} - {e.response.text}")
    except KeyError:
        raise ValueError("Unexpected LM Studio response format")
    except Exception as e:
        raise ValueError(f"LM Studio request failed: {str(e)}")
