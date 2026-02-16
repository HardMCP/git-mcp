"""User tools (read-only)."""

from __future__ import annotations

from fastmcp import FastMCP

from mcp_git.config import get_client


def register(mcp: FastMCP) -> None:
    """Register user tools."""

    @mcp.tool()
    async def get_authenticated_user(provider: str = "") -> str:
        """Get the authenticated user's profile (who am I).

        Requires: GitHub — (implicit with any token) | GitLab — read_user scope

        Args:
            provider: Provider instance name (empty = default).
        """
        client = get_client(provider)
        user = await client.get_authenticated_user()
        return user.to_text()

    @mcp.tool()
    async def get_user(provider: str = "", username: str = "") -> str:
        """Get a user's public profile. GitHub only.

        Requires: GitHub — (public endpoint)

        Args:
            provider: Provider instance name (empty = default).
            username: Username to look up.
        """
        client = get_client(provider)
        user = await client.get_user(username)
        return user.to_text()

    @mcp.tool()
    async def list_organizations(
        provider: str = "", username: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """List organizations/groups for a user or the authenticated user.

        Requires: GitHub — Administration: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            username: Username (empty = authenticated user). GitHub only for specific user.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        orgs = await client.list_organizations(username=username, per_page=per_page, page=page)
        return "\n".join(o.to_text() for o in orgs)
