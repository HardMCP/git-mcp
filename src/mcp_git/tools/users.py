"""User tools (read-only)."""

from __future__ import annotations

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    """Register user tools."""

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_authenticated_user() -> str:
        """Get the authenticated user's profile (who am I).

        Requires: GitHub -- (implicit with any token) | GitLab -- read_user scope
        """
        user = await client.get_authenticated_user()
        return str(user)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_user(username: str = "") -> str:
        """Get a user's public profile. GitHub only.

        Requires: GitHub -- (public endpoint)

        Args:
            username: Username to look up.
        """
        user = await client.get_user(username)
        return str(user)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_organizations(
        username: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """List organizations/groups for a user or the authenticated user.

        Requires: GitHub -- Administration: Read | GitLab -- read_api scope

        Args:
            username: Username (empty = authenticated user). GitHub only for specific user.
            per_page: Results per page.
            page: Page number.
        """
        orgs = await client.list_organizations(username=username, per_page=per_page, page=page)
        return "\n".join(str(o) for o in orgs)
