"""Repository tools."""

from __future__ import annotations

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    """Register repository tools."""

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_repos(
        owner: str = "",
        org: str = "",
        visibility: str = "all",
        sort: str = "updated",
        per_page: int = 30,
        page: int = 1,
    ) -> str:
        """List repositories for a user, org, or the authenticated user.

        Requires: GitHub -- Repository: Read | GitLab -- read_api scope

        Args:
            owner: Username to list repos for. Empty = authenticated user.
            org: Organization/group name. Takes priority over owner.
            visibility: Filter: all, public, private.
            sort: Sort by: created, updated.
            per_page: Results per page (max 100).
            page: Page number.
        """
        repos = await client.list_repos(owner=owner, org=org, visibility=visibility, sort=sort, per_page=per_page, page=page)
        return "\n".join(str(r) for r in repos)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_repo(repo_path: str = "") -> str:
        """Get detailed information about a repository.

        Requires: GitHub -- Repository: Read | GitLab -- read_api scope

        Args:
            repo_path: Repository path (e.g. 'owner/repo' for GitHub, 'group/project' or ID for GitLab).
        """
        repo = await client.get_repo(repo_path)
        return str(repo)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_repo(
        name: str = "",
        description: str = "",
        private: bool = True,
        auto_init: bool = True,
        org: str = "",
    ) -> str:
        """Create a new repository.

        Requires: GitHub -- Repository: Write | GitLab -- api scope

        Args:
            name: Repository name.
            description: Repository description.
            private: Whether the repo is private.
            auto_init: Initialize with a README.
            org: Create under this organization/group. Empty = personal.
        """
        repo = await client.create_repo(name=name, description=description, private=private, auto_init=auto_init, org=org)
        return str(repo)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_branches(
        repo_path: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """List branches in a repository.

        Requires: GitHub -- Repository: Read | GitLab -- read_repository scope

        Args:
            repo_path: Repository path.
            per_page: Results per page.
            page: Page number.
        """
        branches = await client.list_branches(repo_path, per_page=per_page, page=page)
        return "\n".join(str(b) for b in branches)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_branch(repo_path: str = "", branch: str = "") -> str:
        """Get details of a specific branch.

        Requires: GitHub -- Repository: Read | GitLab -- read_repository scope

        Args:
            repo_path: Repository path.
            branch: Branch name.
        """
        b = await client.get_branch(repo_path, branch)
        return str(b)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_branch(
        repo_path: str = "", branch: str = "", from_ref: str = "main",
    ) -> str:
        """Create a new branch from an existing ref.

        Requires: GitHub -- Repository: Write | GitLab -- write_repository scope

        Args:
            repo_path: Repository path.
            branch: New branch name.
            from_ref: Source branch or SHA to branch from.
        """
        b = await client.create_branch(repo_path, branch, from_ref)
        return str(b)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_repo_tree(
        repo_path: str = "", path: str = "", ref: str = "",
        per_page: int = 30, page: int = 1,
    ) -> str:
        """Browse directory contents in a repository.

        Requires: GitHub -- Repository: Read | GitLab -- read_repository scope

        Args:
            repo_path: Repository path.
            path: Directory path (empty for root).
            ref: Branch, tag, or commit SHA.
            per_page: Results per page.
            page: Page number.
        """
        items = await client.list_repo_tree(repo_path, path=path, ref=ref, per_page=per_page, page=page)
        return "\n".join(str(i) for i in items)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_file(
        repo_path: str = "", file_path: str = "", ref: str = "",
    ) -> str:
        """Read file content from a repository. Returns decoded content.

        Requires: GitHub -- Repository: Read | GitLab -- read_repository scope

        Args:
            repo_path: Repository path.
            file_path: File path within the repository.
            ref: Branch, tag, or commit SHA (empty = default branch).
        """
        fc = await client.get_file(repo_path, file_path, ref=ref)
        return str(fc)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_or_update_file(
        repo_path: str = "",
        file_path: str = "",
        content: str = "",
        message: str = "",
        branch: str = "",
        sha: str = "",
    ) -> str:
        """Create or update a file in a repository via a commit.

        Requires: GitHub -- Repository: Write | GitLab -- write_repository scope

        Args:
            repo_path: Repository path.
            file_path: File path.
            content: File content (plain text).
            message: Commit message.
            branch: Target branch (empty = default).
            sha: SHA of file being replaced (required for GitHub updates, ignored for GitLab).
        """
        return await client.create_or_update_file(repo_path, file_path, content, message, branch=branch, sha=sha)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def compare_branches(
        repo_path: str = "", base: str = "", head: str = "",
    ) -> str:
        """Compare two branches, tags, or commits.

        Requires: GitHub -- Repository: Read | GitLab -- read_repository scope

        Args:
            repo_path: Repository path.
            base: Base ref.
            head: Head ref.
        """
        return await client.compare_branches(repo_path, base, head)
