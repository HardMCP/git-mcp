"""Auto-register all tool modules."""

from fastmcp import FastMCP

from mcp_git.tools import (
    repos as repos_tools,
    issues as issues_tools,
    merge_requests as mr_tools,
    pipelines as pipelines_tools,
    users as users_tools,
    search as search_tools,
    batch as batch_tools,
)


def register_all(mcp: FastMCP) -> None:
    """Register all tools with the MCP server."""
    repos_tools.register(mcp)
    issues_tools.register(mcp)
    mr_tools.register(mcp)
    pipelines_tools.register(mcp)
    users_tools.register(mcp)
    search_tools.register(mcp)
    batch_tools.register(mcp)
