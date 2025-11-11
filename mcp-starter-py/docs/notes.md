# Development Notes

## Vector Store Concepts

A vector store enables semantic search by converting text into high-dimensional vectors
(embeddings). Similar concepts are represented by vectors that are close together in
vector space.

### How RAG Works

1. **Indexing**: Documents are split into chunks and converted to embeddings
2. **Storage**: Vectors are stored in a database (ChromaDB in our case)
3. **Retrieval**: Query is converted to a vector and similar chunks are found
4. **Generation**: Retrieved context is used to generate responses

### MCP Protocol

The Model Context Protocol allows Claude to access external tools and data sources.
Tools are defined with JSON schemas and can be called during conversations.

## Project Structure

This starter toolkit provides a foundation for building MCP servers with Python.
All tools follow security best practices with allowlists and read-only defaults.
