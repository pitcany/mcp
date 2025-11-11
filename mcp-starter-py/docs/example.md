# Example Documentation

This is a sample markdown file for testing the MCP Starter Toolkit.

## Features

- File search and read capabilities
- HTTP fetching with domain allowlists
- Git integration (read-only)
- Code navigation tools
- Restricted shell access
- Local LLM bridge (Ollama, LM Studio)
- RAG with vector search

## TODO Items

- Test search_files tool
- Verify HTTP fetch with allowlist
- Index this file for RAG search
- Try semantic search queries

## Notes

This file can be indexed using `rag_index` and searched with `rag_search` to test
the vector store functionality. The embedding model will convert text chunks into
vectors for semantic similarity matching.
