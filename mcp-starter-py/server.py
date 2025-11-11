#!/usr/bin/env python3
"""
MCP Starter Toolkit - Python Server

A practical starter toolkit for local use with Claude Desktop.
Provides filesystem, HTTP, git, code navigation, shell, LLM, and RAG tools.
"""

import sys
from typing import Optional, List

# Import mcp SDK
from mcp.server import Server
from mcp.types import Tool, TextContent, Prompt, PromptMessage, GetPromptResult
import mcp.server.stdio

# Import our tool modules
from tools import files, http_fetch, prompts, git_tools, code_nav, shell, llm_bridge, rag

# Create server instance
app = Server("mcp-starter-py")


# ============================================================================
# Tool Registrations
# ============================================================================

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools."""
    return [
        Tool(
            name="search_files",
            description="Search for files by name or content. Case-insensitive substring match.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (substring match)"
                    },
                    "root": {
                        "type": "string",
                        "description": "Root directory to search (optional)"
                    },
                    "exts": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "File extensions to search (e.g., ['.md', '.py'])"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="read_file",
            description="Read a text file and return its contents. Truncates if too long.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "File path to read"
                    },
                    "max_chars": {
                        "type": "integer",
                        "description": "Maximum characters to return (default: 200000)"
                    }
                },
                "required": ["path"]
            }
        ),
        Tool(
            name="fetch",
            description="Fetch a URL and return response. Domain must be in allowlist.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL to fetch"
                    },
                    "timeout_s": {
                        "type": "integer",
                        "description": "Request timeout in seconds (default: 20)"
                    }
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="git_status",
            description="Get git repository status (branch, untracked, modified, staged files).",
            inputSchema={
                "type": "object",
                "properties": {
                    "repo_path": {
                        "type": "string",
                        "description": "Repository path (optional, defaults to project root)"
                    }
                }
            }
        ),
        Tool(
            name="git_diff",
            description="Get git diff output for changes.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Optional file path to diff"
                    },
                    "context": {
                        "type": "integer",
                        "description": "Number of context lines (default: 3)"
                    },
                    "repo_path": {
                        "type": "string",
                        "description": "Repository path (optional)"
                    }
                }
            }
        ),
        Tool(
            name="git_log",
            description="Get recent commit history.",
            inputSchema={
                "type": "object",
                "properties": {
                    "n": {
                        "type": "integer",
                        "description": "Number of commits to retrieve (default: 10)"
                    },
                    "repo_path": {
                        "type": "string",
                        "description": "Repository path (optional)"
                    }
                }
            }
        ),
        Tool(
            name="list_project_files",
            description="List all project files matching extensions.",
            inputSchema={
                "type": "object",
                "properties": {
                    "exts": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "File extensions (e.g., ['.py', '.ts'])"
                    },
                    "max_files": {
                        "type": "integer",
                        "description": "Maximum files to return (default: 5000)"
                    },
                    "root": {
                        "type": "string",
                        "description": "Root directory (optional)"
                    }
                }
            }
        ),
        Tool(
            name="open_snippet",
            description="Read a specific line range from a file.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "File path"
                    },
                    "start": {
                        "type": "integer",
                        "description": "Starting line number (1-indexed, default: 1)"
                    },
                    "end": {
                        "type": "integer",
                        "description": "Ending line number (inclusive, default: 200)"
                    },
                    "root": {
                        "type": "string",
                        "description": "Root directory (optional)"
                    }
                },
                "required": ["path"]
            }
        ),
        Tool(
            name="run",
            description="Run an allowlisted shell command. Only diagnostic commands allowed.",
            inputSchema={
                "type": "object",
                "properties": {
                    "cmd": {
                        "type": "string",
                        "description": "Command name (must be in allowlist)"
                    },
                    "args": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Command arguments"
                    }
                },
                "required": ["cmd"]
            }
        ),
        Tool(
            name="llm_generate",
            description="Generate text using a local LLM (Ollama or LM Studio).",
            inputSchema={
                "type": "object",
                "properties": {
                    "provider": {
                        "type": "string",
                        "description": "Provider: 'ollama' or 'lmstudio'",
                        "enum": ["ollama", "lmstudio"]
                    },
                    "model": {
                        "type": "string",
                        "description": "Model name (e.g., 'llama3.2', 'gpt-3.5-turbo')"
                    },
                    "prompt": {
                        "type": "string",
                        "description": "Input prompt"
                    },
                    "max_tokens": {
                        "type": "integer",
                        "description": "Maximum tokens to generate (default: 512)"
                    },
                    "temperature": {
                        "type": "number",
                        "description": "Sampling temperature 0.0-2.0 (default: 0.7)"
                    }
                },
                "required": ["provider", "model", "prompt"]
            }
        ),
        Tool(
            name="rag_index",
            description="Index a document into the local RAG vector store.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to text file to index"
                    }
                },
                "required": ["path"]
            }
        ),
        Tool(
            name="rag_search",
            description="Search the RAG vector store for relevant documents.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    },
                    "k": {
                        "type": "integer",
                        "description": "Number of results to return (default: 5)"
                    }
                },
                "required": ["query"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        # Filesystem tools
        if name == "search_files":
            result = files.search_files(
                query=arguments["query"],
                root=arguments.get("root"),
                exts=arguments.get("exts")
            )
            return [TextContent(type="text", text=str(result))]

        elif name == "read_file":
            result = files.read_file(
                path=arguments["path"],
                max_chars=arguments.get("max_chars", 200000)
            )
            return [TextContent(type="text", text=result)]

        # HTTP tool
        elif name == "fetch":
            result = http_fetch.fetch(
                url=arguments["url"],
                timeout_s=arguments.get("timeout_s", 20)
            )
            return [TextContent(type="text", text=str(result))]

        # Git tools
        elif name == "git_status":
            result = git_tools.git_status(
                repo_path=arguments.get("repo_path")
            )
            return [TextContent(type="text", text=result)]

        elif name == "git_diff":
            result = git_tools.git_diff(
                path=arguments.get("path"),
                context=arguments.get("context", 3),
                repo_path=arguments.get("repo_path")
            )
            return [TextContent(type="text", text=result)]

        elif name == "git_log":
            result = git_tools.git_log(
                n=arguments.get("n", 10),
                repo_path=arguments.get("repo_path")
            )
            return [TextContent(type="text", text=str(result))]

        # Code navigation tools
        elif name == "list_project_files":
            result = code_nav.list_project_files(
                exts=arguments.get("exts"),
                max_files=arguments.get("max_files", 5000),
                root=arguments.get("root")
            )
            return [TextContent(type="text", text=str(result))]

        elif name == "open_snippet":
            result = code_nav.open_snippet(
                path=arguments["path"],
                start=arguments.get("start", 1),
                end=arguments.get("end", 200),
                root=arguments.get("root")
            )
            return [TextContent(type="text", text=result)]

        # Shell tool
        elif name == "run":
            result = shell.run(
                cmd=arguments["cmd"],
                args=arguments.get("args", [])
            )
            return [TextContent(type="text", text=str(result))]

        # LLM bridge
        elif name == "llm_generate":
            result = llm_bridge.llm_generate(
                provider=arguments["provider"],
                model=arguments["model"],
                prompt=arguments["prompt"],
                max_tokens=arguments.get("max_tokens", 512),
                temperature=arguments.get("temperature", 0.7)
            )
            return [TextContent(type="text", text=result)]

        # RAG tools
        elif name == "rag_index":
            result = rag.rag_index(path=arguments["path"])
            return [TextContent(type="text", text=result)]

        elif name == "rag_search":
            result = rag.rag_search(
                query=arguments["query"],
                k=arguments.get("k", 5)
            )
            return [TextContent(type="text", text=str(result))]

        else:
            raise ValueError(f"Unknown tool: {name}")

    except Exception as e:
        # Return error as text content
        return [TextContent(type="text", text=f"Error: {str(e)}")]


# ============================================================================
# Prompt Registrations
# ============================================================================

@app.list_prompts()
async def list_prompts() -> list[Prompt]:
    """List all available prompts."""
    return [
        Prompt(
            name="summarize",
            description="Summarize text in bullet points",
            arguments=[
                {
                    "name": "text",
                    "description": "Text to summarize",
                    "required": True
                },
                {
                    "name": "bullets",
                    "description": "Number of bullet points (default: 5)",
                    "required": False
                }
            ]
        ),
        Prompt(
            name="rewrite",
            description="Rewrite text in a specific style",
            arguments=[
                {
                    "name": "text",
                    "description": "Text to rewrite",
                    "required": True
                },
                {
                    "name": "style",
                    "description": "Target style: 'concise-professional', 'technical', 'casual', 'concise-technical' (default: 'concise-professional')",
                    "required": False
                }
            ]
        )
    ]


@app.get_prompt()
async def get_prompt(name: str, arguments: dict) -> GetPromptResult:
    """Handle prompt requests."""
    if name == "summarize":
        text = arguments.get("text", "")
        bullets = int(arguments.get("bullets", 5))
        messages = prompts.summarize_prompt(text, bullets)

        return GetPromptResult(
            messages=[
                PromptMessage(
                    role=msg["role"],
                    content=msg["content"]
                )
                for msg in messages
            ]
        )

    elif name == "rewrite":
        text = arguments.get("text", "")
        style = arguments.get("style", "concise-professional")
        messages = prompts.rewrite_prompt(text, style)

        return GetPromptResult(
            messages=[
                PromptMessage(
                    role=msg["role"],
                    content=msg["content"]
                )
                for msg in messages
            ]
        )

    else:
        raise ValueError(f"Unknown prompt: {name}")


# ============================================================================
# Main Entry Point
# ============================================================================

async def main():
    """Run the MCP server."""
    # Log startup to stderr (never stdout!)
    print("MCP Starter Toolkit server starting...", file=sys.stderr)
    print(f"Project root: {__file__}", file=sys.stderr)

    # Run stdio server
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
