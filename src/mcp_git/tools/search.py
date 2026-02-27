"""Search tools."""

from __future__ import annotations

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    """Register search tools."""

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def search_code(
        query: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """Search code across repositories. GitHub only.

        Requires: GitHub -- Repository: Read

        Args:
            query: Search query (provider search syntax).
            per_page: Results per page (max 100).
            page: Page number.
        """
        total, results = await client.search_code(query, per_page=per_page, page=page)
        header = f"total_count: {total}"
        body = "\n".join(str(r) for r in results)
        return f"{header}\n{body}"

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def search_issues(
        query: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """Search issues and pull requests. GitHub only.

        Requires: GitHub -- Issues: Read

        Args:
            query: Search query.
            per_page: Results per page (max 100).
            page: Page number.
        """
        total, results = await client.search_issues(query, per_page=per_page, page=page)
        header = f"total_count: {total}"
        body = "\n".join(str(r) for r in results)
        return f"{header}\n{body}"

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def search_repos(
        query: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """Search repositories. GitHub only.

        Requires: GitHub -- Repository: Read

        Args:
            query: Search query.
            per_page: Results per page (max 100).
            page: Page number.
        """
        total, results = await client.search_repos(query, per_page=per_page, page=page)
        header = f"total_count: {total}"
        body = "\n".join(str(r) for r in results)
        return f"{header}\n{body}"
