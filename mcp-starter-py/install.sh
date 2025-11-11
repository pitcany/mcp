#!/bin/bash
# MCP Starter Toolkit - Installation Script
# Run with: bash install.sh

set -e

echo "🚀 MCP Starter Toolkit - Installation"
echo "======================================"
echo ""

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10+ first."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python $PYTHON_VERSION found"

# Check for uv
if command -v uv &> /dev/null; then
    echo "✅ uv found, using uv for installation"
    USE_UV=true
else
    echo "⚠️  uv not found, using pip (install uv for faster installs: curl -LsSf https://astral.sh/uv/install.sh | sh)"
    USE_UV=false
fi

echo ""
echo "Creating virtual environment..."
if [ "$USE_UV" = true ]; then
    uv venv
else
    python3 -m venv .venv
fi

echo "✅ Virtual environment created"
echo ""

# Activate virtualenv
echo "Activating virtual environment..."
source .venv/bin/activate

echo ""
echo "Installing dependencies..."
if [ "$USE_UV" = true ]; then
    uv pip install "mcp[cli]" httpx pydantic gitpython typing-extensions
    echo ""
    echo "Installing ML dependencies (this may take a moment)..."
    uv pip install chromadb sentence-transformers numpy
else
    pip install "mcp[cli]" httpx pydantic gitpython typing-extensions
    echo ""
    echo "Installing ML dependencies (this may take a moment)..."
    pip install chromadb sentence-transformers numpy
fi

echo ""
echo "✅ All dependencies installed"
echo ""

# Make server executable
chmod +x server.py

# Get absolute path
ABS_PATH=$(cd "$(dirname "$0")" && pwd)

echo "======================================"
echo "✅ Installation complete!"
echo "======================================"
echo ""
echo "📋 Next steps:"
echo ""
echo "1. Add this to ~/Library/Application Support/Claude/claude_desktop_config.json:"
echo ""
cat <<EOF
{
  "mcpServers": {
    "mcp-starter-py": {
      "command": "uv",
      "args": [
        "--directory",
        "$ABS_PATH",
        "run",
        "server.py"
      ],
      "env": {
        "DOCS_DIR": "$ABS_PATH/docs",
        "ALLOWED_DOMAINS": "api.github.com,localhost,127.0.0.1,docs.python.org,httpbin.org",
        "ALLOWED_CMDS": "ls,du,df,ps,uptime,whoami,uname,pwd,date",
        "OLLAMA_BASE_URL": "http://localhost:11434",
        "LMSTUDIO_BASE_URL": "http://localhost:1234",
        "EMBED_MODEL": "sentence-transformers/all-MiniLM-L6-v2"
      }
    }
  }
}
EOF
echo ""
echo "2. Quit Claude Desktop completely (Cmd+Q)"
echo "3. Relaunch Claude Desktop"
echo "4. Test with: 'Use tool search_files with query \"RAG\"'"
echo ""
echo "📖 See README.md for full documentation and test commands"
echo ""
