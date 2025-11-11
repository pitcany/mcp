# MCP Starter Toolkit (Python)

A production-ready **Model Context Protocol (MCP)** server in Python, designed for local use with Claude Desktop. Ships with practical tools for development workflows: filesystem operations, HTTP fetching, git integration, code navigation, restricted shell access, local LLM bridging (Ollama/LM Studio), and RAG with vector search.

## Features

### Tier 1 — Instant Utility
- **Filesystem**: Search files by name/content, read with size limits
- **HTTP Fetcher**: Domain-allowlisted URL fetching
- **Prompts**: Named prompts for summarization and rewriting

### Tier 2 — Dev Productivity
- **Git Assistant**: Read-only status, diff, and log
- **Code Navigation**: List project files, extract line ranges
- **Shell Runner**: Allowlisted diagnostic commands only

### Tier 3 — Personal ML Workflows
- **Local LLM Bridge**: Unified interface for Ollama and LM Studio
- **RAG**: Document indexing and semantic search with ChromaDB

## Requirements

- **Python 3.10+** (tested on 3.11+)
- **macOS** (adaptable to Linux/Windows)
- **uv** (recommended) or pip for dependency management
- **Claude Desktop** for MCP integration

## Quick Start

### 1. Install Dependencies

**Using `uv` (recommended):**

```bash
cd mcp-starter-py

# Create virtual environment
uv venv

# Activate
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate    # Windows

# Install dependencies
uv pip install "mcp[cli]" httpx pydantic gitpython typing-extensions
uv pip install chromadb sentence-transformers numpy
```

**Using `pip` (fallback):**

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install "mcp[cli]" httpx pydantic gitpython typing-extensions
pip install chromadb sentence-transformers numpy
```

### 2. Test Server Locally

```bash
# Make server executable
chmod +x server.py

# Run with uv
uv run server.py

# Or with python directly
python server.py
```

The server communicates via stdio (JSON-RPC). You should see startup logs on stderr but no stdout output.

### 3. Configure Claude Desktop

Edit your Claude Desktop config file:

**Path:** `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)

**Add this configuration** (replace `/ABSOLUTE/PATH/TO/mcp-starter-py` with your actual path):

```json
{
  "mcpServers": {
    "mcp-starter-py": {
      "command": "uv",
      "args": [
        "--directory",
        "/ABSOLUTE/PATH/TO/mcp-starter-py",
        "run",
        "server.py"
      ],
      "env": {
        "DOCS_DIR": "/ABSOLUTE/PATH/TO/mcp-starter-py/docs",
        "ALLOWED_DOMAINS": "api.github.com,localhost,127.0.0.1,docs.python.org,httpbin.org",
        "ALLOWED_CMDS": "ls,du,df,ps,uptime,whoami,uname,pwd,date",
        "OLLAMA_BASE_URL": "http://localhost:11434",
        "LMSTUDIO_BASE_URL": "http://localhost:1234",
        "EMBED_MODEL": "sentence-transformers/all-MiniLM-L6-v2",
        "MAX_FILE_SIZE": "2097152",
        "ALLOW_OUTSIDE_PROJECT": "false"
      }
    }
  }
}
```

**Important:** Quit Claude Desktop completely and relaunch for changes to take effect.

## Tool Reference

### Filesystem Tools

#### `search_files`
Search for files by name or content (case-insensitive substring match).

**Parameters:**
- `query` (string, required): Search term
- `root` (string, optional): Root directory (defaults to `DOCS_DIR`)
- `exts` (array, optional): File extensions (e.g., `[".md", ".py"]`)

**Example:**
```
Use tool search_files with query "vector store"
```

#### `read_file`
Read a text file and return contents.

**Parameters:**
- `path` (string, required): File path
- `max_chars` (integer, optional): Max characters to return (default: 200,000)

**Example:**
```
Use tool read_file with path "docs/notes.md"
```

### HTTP Tools

#### `fetch`
Fetch a URL (domain must be allowlisted).

**Parameters:**
- `url` (string, required): URL to fetch
- `timeout_s` (integer, optional): Timeout in seconds (default: 20)

**Example:**
```
Use tool fetch with url "https://api.github.com"
```

### Git Tools

#### `git_status`
Get repository status (branch, untracked/modified/staged files).

**Parameters:**
- `repo_path` (string, optional): Repository path (defaults to project root)

#### `git_diff`
Get unified diff output.

**Parameters:**
- `path` (string, optional): Specific file to diff
- `context` (integer, optional): Context lines (default: 3)
- `repo_path` (string, optional): Repository path

#### `git_log`
Get recent commit history.

**Parameters:**
- `n` (integer, optional): Number of commits (default: 10)
- `repo_path` (string, optional): Repository path

### Code Navigation

#### `list_project_files`
List all project files matching extensions.

**Parameters:**
- `exts` (array, optional): Extensions (default: common code/doc types)
- `max_files` (integer, optional): Max results (default: 5000)
- `root` (string, optional): Root directory

#### `open_snippet`
Read specific line range from a file.

**Parameters:**
- `path` (string, required): File path
- `start` (integer, optional): Start line (1-indexed, default: 1)
- `end` (integer, optional): End line (inclusive, default: 200)
- `root` (string, optional): Root directory

### Shell Tools

#### `run`
Execute an allowlisted command.

**Parameters:**
- `cmd` (string, required): Command name (must be in allowlist)
- `args` (array, optional): Command arguments

**Example:**
```
Use tool run with cmd "uname" and args ["-a"]
```

### LLM Bridge

#### `llm_generate`
Generate text using a local LLM provider.

**Parameters:**
- `provider` (string, required): "ollama" or "lmstudio"
- `model` (string, required): Model name (e.g., "llama3.2")
- `prompt` (string, required): Input prompt
- `max_tokens` (integer, optional): Max tokens (default: 512)
- `temperature` (number, optional): Temperature 0.0-2.0 (default: 0.7)

**Example:**
```
Use tool llm_generate with provider "ollama", model "llama3.2", and prompt "Explain RAG in one sentence"
```

### RAG Tools

#### `rag_index`
Index a document into the vector store.

**Parameters:**
- `path` (string, required): Path to text file

**Example:**
```
Use tool rag_index with path "docs/notes.md"
```

#### `rag_search`
Search the vector store for relevant documents.

**Parameters:**
- `query` (string, required): Search query
- `k` (integer, optional): Number of results (default: 5)

**Example:**
```
Use tool rag_search with query "how does RAG work" and k 3
```

## Prompts

### `summarize`
Generate a summary in bullet points.

**Arguments:**
- `text` (string, required): Text to summarize
- `bullets` (integer, optional): Number of bullet points (default: 5)

### `rewrite`
Rewrite text in a specific style.

**Arguments:**
- `text` (string, required): Text to rewrite
- `style` (string, optional): Style name (default: "concise-professional")
  - Options: `concise-professional`, `technical`, `casual`, `concise-technical`

## Configuration

All configuration is via environment variables (set in Claude Desktop config or shell):

### Filesystem
- `DOCS_DIR`: Default search root (default: `./docs`)
- `MAX_FILE_SIZE`: Max file size in bytes (default: 2MB)
- `MAX_CHARS`: Max characters to return (default: 200,000)
- `ALLOW_OUTSIDE_PROJECT`: Allow access outside project root (default: `false`)

### HTTP
- `ALLOWED_DOMAINS`: Comma-separated domain allowlist
- `HTTP_TIMEOUT`: Request timeout in seconds (default: 20)

### Shell
- `ALLOWED_CMDS`: Comma-separated command allowlist

### LLM Bridge
- `OLLAMA_BASE_URL`: Ollama endpoint (default: `http://localhost:11434`)
- `LMSTUDIO_BASE_URL`: LM Studio endpoint (default: `http://localhost:1234`)

### RAG
- `RAG_STORE_DIR`: ChromaDB storage path (default: `./rag_store`)
- `EMBED_MODEL`: Sentence-transformers model (default: `sentence-transformers/all-MiniLM-L6-v2`)
- `RAG_CHUNK_SIZE`: Chunk size in tokens (default: 512)
- `RAG_CHUNK_OVERLAP`: Overlap between chunks (default: 50)

## Security Notes

### Design Principles
1. **Read-only by default**: No write operations (git, filesystem) unless explicitly enabled
2. **Allowlists everywhere**: HTTP domains, shell commands, file paths
3. **Size limits**: Files, outputs, and API responses are capped
4. **Traversal protection**: Prevents access outside project root by default
5. **No stdout pollution**: All logs go to stderr (MCP requirement)

### Specific Mitigations
- **Domain allowlist** prevents arbitrary HTTP requests
- **Command allowlist** prevents arbitrary shell execution
- **Path resolution** prevents directory traversal attacks
- **Size caps** prevent DoS via large files/responses
- **Binary detection** prevents crashes on non-text files
- **Timeout limits** prevent hanging on network/LLM calls

### Prompt Injection Precautions
- Tools do **not** execute arbitrary code from user input
- Shell commands are restricted to a fixed allowlist
- LLM prompts are sent as-is (no interpolation with dangerous ops)
- File reads are strictly bounded by size and path rules

### What's NOT Protected
- **Local LLM outputs**: Ollama/LM Studio responses are unfiltered
- **RAG content**: Indexed documents are trusted; malicious content could influence search results
- **Environment variables**: Sensitive tokens should not be in env (use secure storage)

## Extending the Toolkit

### Adding a New Tool

1. **Create a new module** in `tools/` (e.g., `tools/my_tool.py`)
2. **Implement your function** with type hints and docstrings
3. **Register in `server.py`**:
   - Add to `list_tools()` with schema
   - Add handler in `call_tool()`
4. **Update this README** with tool documentation

### Adding a New Prompt

1. **Add function in `tools/prompts.py`** returning message list
2. **Register in `server.py`**:
   - Add to `list_prompts()`
   - Add handler in `get_prompt()`

### Modifying Allowlists

Edit environment variables in Claude Desktop config:

```json
"env": {
  "ALLOWED_DOMAINS": "example.com,api.myservice.com",
  "ALLOWED_CMDS": "ls,du,df,git,npm"
}
```

Restart Claude Desktop after changes.

## Troubleshooting

### Server won't start
- Check Python version: `python --version` (need 3.10+)
- Verify dependencies: `uv pip list` or `pip list`
- Check logs in Claude Desktop: Help → View Logs

### "Command not in allowlist"
- Add command to `ALLOWED_CMDS` in config
- Restart Claude Desktop

### "Domain not in allowlist"
- Add domain to `ALLOWED_DOMAINS` in config
- Restart Claude Desktop

### RAG model download fails
- First run downloads ~80MB model
- Check internet connection
- Try manual download: `python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"`

### LLM bridge connection errors
- **Ollama**: Ensure running with `ollama serve`
- **LM Studio**: Ensure server is started and port matches config

### File access denied
- Check `ALLOW_OUTSIDE_PROJECT` setting
- Verify file permissions
- Use absolute paths or paths relative to project root

## Testing

### Manual Tests in Claude Desktop

After connecting the server, test each tool category:

**Files:**
```
Use tool search_files with query "RAG"
Use tool read_file with path "docs/notes.md"
```

**HTTP:**
```
Use tool fetch with url "https://api.github.com"
```

**Git:**
```
Use tool git_status
Use tool git_log with n 5
```

**Code Nav:**
```
Use tool list_project_files with exts [".py", ".md"]
Use tool open_snippet with path "server.py" and start 1 and end 50
```

**Shell:**
```
Use tool run with cmd "uname" and args ["-a"]
Use tool run with cmd "ls" and args ["-lh", "docs"]
```

**LLM (requires Ollama/LM Studio running):**
```
Use tool llm_generate with provider "ollama", model "llama3.2", prompt "Say hello in 5 words"
```

**RAG:**
```
Use tool rag_index with path "docs/notes.md"
Use tool rag_search with query "vector embeddings" and k 3
```

**Prompts:**
```
Run prompt summarize on the contents of docs/notes.md
Run prompt rewrite with style "concise-technical" on this text: [paste text]
```

## License

MIT License - feel free to modify and extend for your needs.

## Contributing

This is a starter template. Fork it, extend it, and make it your own! Suggested improvements:
- Add more tools (database connectors, API wrappers, etc.)
- Implement write operations with proper safeguards
- Add structured logging (JSON logs to stderr)
- Create unit tests for each tool module
- Add OpenAI/Anthropic API bridge (in addition to local LLMs)

---

**Built with:**
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [ChromaDB](https://www.trychroma.com/)
- [Sentence Transformers](https://www.sbert.net/)
- [GitPython](https://gitpython.readthedocs.io/)
- [httpx](https://www.python-httpx.org/)
