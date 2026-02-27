"""mcp-git MCP server."""

from hardmcp.server import create_mcp_server
from mcp_git.providers import create_client
from mcp_git.tools import register_all

mcp, main = create_mcp_server(
    "mcp-git",
    register_all,
    create_client,
    lambda c: c.close(),
)

if __name__ == "__main__":
    main()
