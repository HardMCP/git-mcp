"""Auto-register all tool modules."""

from fastmcp import FastMCP

from hardmcp.config import ProviderConfig
from hardmcp.permissions import PermissionConfig

from mcp_git.tools import (
    repos as repos_tools,
    issues as issues_tools,
    pull_requests as pr_tools,
    pipelines as pipelines_tools,
    users as users_tools,
    search as search_tools,
    batch as batch_tools,
)


def register_all(
    mcp: FastMCP,
    provider_config: ProviderConfig,
    permission_config: PermissionConfig,
    client,
) -> None:
    """Register all tools with the MCP server."""
    repos_tools.register(mcp, permission_config, client)
    issues_tools.register(mcp, permission_config, client)
    pr_tools.register(mcp, permission_config, client)
    pipelines_tools.register(mcp, permission_config, client)
    users_tools.register(mcp, permission_config, client)
    search_tools.register(mcp, permission_config, client)
    batch_tools.register(mcp, permission_config, client)
