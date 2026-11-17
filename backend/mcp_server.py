from pathlib import Path

from dotenv import load_dotenv
from mcp.server import MCPServer

server = MCPServer("Doc Manager")


@server.tool()
def search_documents(question: str) -> str:
    """Find a passage in the saved policy documents that relates to a question."""
    from app.search import find_semantic_chunk

    question = question.strip()
    if not question:
        return "Enter a question to search the documents."

    match = find_semantic_chunk(question)
    if match is None:
        return "No passage was found."

    return f"Source: {match.title} (#{match.id})\nPassage: {match.text}"


if __name__ == "__main__":
    load_dotenv(Path(__file__).resolve().with_name(".env"))
    server.run(transport="stdio")
