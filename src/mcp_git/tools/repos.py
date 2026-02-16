"""Repository tools."""

from __future__ import annotations

from fastmcp import FastMCP

from mcp_git.config import get_client


def register(mcp: FastMCP) -> None:
    """Register repository tools."""

    @mcp.tool()
    async def list_repos(
        provider: str = "",
        owner: str = "",
        org: str = "",
        visibility: str = "all",
        sort: str = "updated",
        per_page: int = 30,
        page: int = 1,
    ) -> str:
        """List repositories for a user, org, or the authenticated user.

        Requires: GitHub — Repository: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            owner: Username to list repos for. Empty = authenticated user.
            org: Organization/group name. Takes priority over owner.
            visibility: Filter: all, public, private.
            sort: Sort by: created, updated.
            per_page: Results per page (max 100).
            page: Page number.
        """
        client = get_client(provider)
        repos = await client.list_repos(owner=owner, org=org, visibility=visibility, sort=sort, per_page=per_page, page=page)
        return "\n".join(r.to_text() for r in repos)

    @mcp.tool()
    async def get_repo(provider: str = "", repo_path: str = "") -> str:
        """Get detailed information about a repository.

        Requires: GitHub — Repository: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path (e.g. 'owner/repo' for GitHub, 'group/project' or ID for GitLab).
        """
        client = get_client(provider)
        repo = await client.get_repo(repo_path)
        return repo.to_text()

    @mcp.tool()
    async def create_repo(
        provider: str = "",
        name: str = "",
        description: str = "",
        private: bool = True,
        auto_init: bool = True,
        org: str = "",
    ) -> str:
        """Create a new repository.

        Requires: GitHub — Repository: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            name: Repository name.
            description: Repository description.
            private: Whether the repo is private.
            auto_init: Initialize with a README.
            org: Create under this organization/group. Empty = personal.
        """
        client = get_client(provider)
        repo = await client.create_repo(name=name, description=description, private=private, auto_init=auto_init, org=org)
        return repo.to_text()

    @mcp.tool()
    async def list_branches(
        provider: str = "", repo_path: str = "", per_page: int = 30, page: int = 1,
    ) -> str:
        """List branches in a repository.

        Requires: GitHub — Repository: Read | GitLab — read_repository scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        branches = await client.list_branches(repo_path, per_page=per_page, page=page)
        return "\n".join(b.to_text() for b in branches)

    @mcp.tool()
    async def get_branch(provider: str = "", repo_path: str = "", branch: str = "") -> str:
        """Get details of a specific branch.

        Requires: GitHub — Repository: Read | GitLab — read_repository scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            branch: Branch name.
        """
        client = get_client(provider)
        b = await client.get_branch(repo_path, branch)
        return b.to_text()

    @mcp.tool()
    async def create_branch(
        provider: str = "", repo_path: str = "", branch: str = "", from_ref: str = "main",
    ) -> str:
        """Create a new branch from an existing ref.

        Requires: GitHub — Repository: Write | GitLab — write_repository scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            branch: New branch name.
            from_ref: Source branch or SHA to branch from.
        """
        client = get_client(provider)
        b = await client.create_branch(repo_path, branch, from_ref)
        return b.to_text()

    @mcp.tool()
    async def list_repo_tree(
        provider: str = "", repo_path: str = "", path: str = "", ref: str = "",
        per_page: int = 30, page: int = 1,
    ) -> str:
        """Browse directory contents in a repository.

        Requires: GitHub — Repository: Read | GitLab — read_repository scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            path: Directory path (empty for root).
            ref: Branch, tag, or commit SHA.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        items = await client.list_repo_tree(repo_path, path=path, ref=ref, per_page=per_page, page=page)
        return "\n".join(i.to_text() for i in items)

    @mcp.tool()
    async def get_file(
        provider: str = "", repo_path: str = "", file_path: str = "", ref: str = "",
    ) -> str:
        """Read file content from a repository. Returns decoded content.

        Requires: GitHub — Repository: Read | GitLab — read_repository scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            file_path: File path within the repository.
            ref: Branch, tag, or commit SHA (empty = default branch).
        """
        client = get_client(provider)
        fc = await client.get_file(repo_path, file_path, ref=ref)
        return fc.to_text()

    @mcp.tool()
    async def create_or_update_file(
        provider: str = "",
        repo_path: str = "",
        file_path: str = "",
        content: str = "",
        message: str = "",
        branch: str = "",
        sha: str = "",
    ) -> str:
        """Create or update a file in a repository via a commit.

        Requires: GitHub — Repository: Write | GitLab — write_repository scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            file_path: File path.
            content: File content (plain text).
            message: Commit message.
            branch: Target branch (empty = default).
            sha: SHA of file being replaced (required for GitHub updates, ignored for GitLab).
        """
        client = get_client(provider)
        return await client.create_or_update_file(repo_path, file_path, content, message, branch=branch, sha=sha)

    @mcp.tool()
    async def compare_branches(
        provider: str = "", repo_path: str = "", base: str = "", head: str = "",
    ) -> str:
        """Compare two branches, tags, or commits.

        Requires: GitHub — Repository: Read | GitLab — read_repository scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            base: Base ref.
            head: Head ref.
        """
        client = get_client(provider)
        return await client.compare_branches(repo_path, base, head)
