"""mcp-git MCP server — unified git provider interface."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastmcp import FastMCP

from mcp_git.config import init_clients, close_clients, list_provider_names, get_client
from mcp_git.tools import register_all


@asynccontextmanager
async def lifespan(app: FastMCP) -> AsyncIterator[None]:
    """Initialize providers on startup, close on shutdown."""
    init_clients()
    try:
        yield
    finally:
        await close_clients()


mcp = FastMCP("mcp-git", lifespan=lifespan)

register_all(mcp)


@mcp.tool()
async def list_providers() -> str:
    """List all configured git providers.

    Returns provider names and their types.
    """
    names = list_provider_names()
    if not names:
        return "No providers configured. Set GIT_PROVIDER__*__* env vars."
    lines = []
    for name in names:
        client = get_client(name)
        lines.append(f"===\nname: {name}\ntype: {client.provider_type}\n===")
    return "\n".join(lines)


def main():
    """Run the MCP server."""
    import os

    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    if transport in ("sse", "streamable-http"):
        from mcp_git.auth import TokenAuthMiddleware

        app = mcp.http_app(transport=transport)
        app.add_middleware(TokenAuthMiddleware)

        import uvicorn

        host = os.environ.get("MCP_HOST", "0.0.0.0")
        port = int(os.environ.get("MCP_PORT", "8000"))
        uvicorn.run(app, host=host, port=port)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
