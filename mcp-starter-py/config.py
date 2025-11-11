"""
Configuration module for MCP Starter Toolkit.

Reads environment variables and provides defaults for all tools.
"""

import os
from pathlib import Path
from typing import List

# Project root
PROJECT_ROOT = Path(__file__).parent.resolve()

# ============================================================================
# Filesystem Tools
# ============================================================================
DOCS_DIR = os.getenv("DOCS_DIR", str(PROJECT_ROOT / "docs"))
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 2 * 1024 * 1024))  # 2MB default
MAX_CHARS = int(os.getenv("MAX_CHARS", 200_000))

# ============================================================================
# HTTP Fetcher
# ============================================================================
ALLOWED_DOMAINS_RAW = os.getenv(
    "ALLOWED_DOMAINS",
    "api.github.com,localhost,127.0.0.1,docs.python.org"
)
ALLOWED_DOMAINS: List[str] = [d.strip() for d in ALLOWED_DOMAINS_RAW.split(",") if d.strip()]

HTTP_TIMEOUT = int(os.getenv("HTTP_TIMEOUT", 20))

# ============================================================================
# Shell Runner
# ============================================================================
ALLOWED_CMDS_RAW = os.getenv(
    "ALLOWED_CMDS",
    "ls,du,df,ps,uptime,whoami,uname,pwd,date"
)
ALLOWED_CMDS: List[str] = [c.strip() for c in ALLOWED_CMDS_RAW.split(",") if c.strip()]

# ============================================================================
# Local LLM Bridge
# ============================================================================
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LMSTUDIO_BASE_URL = os.getenv("LMSTUDIO_BASE_URL", "http://localhost:1234")

# ============================================================================
# RAG (Vector Store)
# ============================================================================
RAG_STORE_DIR = os.getenv("RAG_STORE_DIR", str(PROJECT_ROOT / "rag_store"))
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
RAG_CHUNK_SIZE = int(os.getenv("RAG_CHUNK_SIZE", 512))
RAG_CHUNK_OVERLAP = int(os.getenv("RAG_CHUNK_OVERLAP", 50))

# ============================================================================
# Security Defaults
# ============================================================================
# Prevent path traversal outside project root unless explicitly allowed
ALLOW_OUTSIDE_PROJECT = os.getenv("ALLOW_OUTSIDE_PROJECT", "false").lower() == "true"
