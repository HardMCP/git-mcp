"""Search tools."""

from __future__ import annotations

from fastmcp import FastMCP

from mcp_git.config import get_client


def register(mcp: FastMCP) -> None:
    """Register search tools."""

    @mcp.tool()
    async def search_code(
        provider: str = "", query: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """Search code across repositories. GitHub only.

        Requires: GitHub — Repository: Read

        Args:
            provider: Provider instance name (empty = default).
            query: Search query (provider search syntax).
            per_page: Results per page (max 100).
            page: Page number.
        """
        client = get_client(provider)
        total, results = await client.search_code(query, per_page=per_page, page=page)
        header = f"total_count: {total}"
        body = "\n".join(r.to_text() for r in results)
        return f"{header}\n{body}"

    @mcp.tool()
    async def search_issues(
        provider: str = "", query: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """Search issues and merge requests. GitHub only.

        Requires: GitHub — Issues: Read

        Args:
            provider: Provider instance name (empty = default).
            query: Search query.
            per_page: Results per page (max 100).
            page: Page number.
        """
        client = get_client(provider)
        total, results = await client.search_issues(query, per_page=per_page, page=page)
        header = f"total_count: {total}"
        body = "\n".join(r.to_text() for r in results)
        return f"{header}\n{body}"

    @mcp.tool()
    async def search_repos(
        provider: str = "", query: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """Search repositories. GitHub only.

        Requires: GitHub — Repository: Read

        Args:
            provider: Provider instance name (empty = default).
            query: Search query.
            per_page: Results per page (max 100).
            page: Page number.
        """
        client = get_client(provider)
        total, results = await client.search_repos(query, per_page=per_page, page=page)
        header = f"total_count: {total}"
        body = "\n".join(r.to_text() for r in results)
        return f"{header}\n{body}"
