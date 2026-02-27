"""Pull request tools (covers GitHub PRs and GitLab MRs)."""

from __future__ import annotations

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    """Register pull request tools."""

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_pull_requests(
        repo_path: str = "",
        state: str = "open",
        per_page: int = 30,
        page: int = 1,
    ) -> str:
        """List pull requests (GitHub PRs / GitLab MRs).

        Requires: GitHub -- Pull requests: Read | GitLab -- read_api scope

        Args:
            repo_path: Repository path.
            state: Filter by state: open, closed, merged (GitLab), all.
            per_page: Results per page (max 100).
            page: Page number.
        """
        prs = await client.list_pull_requests(repo_path, state=state, per_page=per_page, page=page)
        return "\n".join(str(pr) for pr in prs)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_pull_request(
        repo_path: str = "", pr_number: int = 0,
    ) -> str:
        """Get details of a specific pull request.

        Requires: GitHub -- Pull requests: Read | GitLab -- read_api scope

        Args:
            repo_path: Repository path.
            pr_number: PR number (GitHub PR number / GitLab MR IID).
        """
        pr = await client.get_pull_request(repo_path, pr_number)
        return str(pr)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_pull_request(
        repo_path: str = "",
        title: str = "",
        source_branch: str = "",
        target_branch: str = "",
        body: str = "",
    ) -> str:
        """Create a new pull request.

        Requires: GitHub -- Pull requests: Write | GitLab -- api scope

        Args:
            repo_path: Repository path.
            title: PR title.
            source_branch: Branch containing changes.
            target_branch: Branch to merge into (default: main).
            body: PR description (markdown).
        """
        pr = await client.create_pull_request(repo_path, title, source_branch, target_branch=target_branch, body=body)
        return str(pr)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_pr_files(
        repo_path: str = "", pr_number: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List files changed in a pull request. GitHub only.

        Requires: GitHub -- Pull requests: Read

        Args:
            repo_path: Repository path.
            pr_number: PR number.
            per_page: Results per page.
            page: Page number.
        """
        files = await client.list_pr_files(repo_path, pr_number, per_page=per_page, page=page)
        return "\n".join(str(f) for f in files)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_pr_comments(
        repo_path: str = "", pr_number: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List comments/notes on a pull request.

        Requires: GitHub -- Pull requests: Read | GitLab -- read_api scope

        Args:
            repo_path: Repository path.
            pr_number: PR number.
            per_page: Results per page.
            page: Page number.
        """
        comments = await client.list_pr_comments(repo_path, pr_number, per_page=per_page, page=page)
        return "\n".join(str(c) for c in comments)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_pr_comment(
        repo_path: str = "", pr_number: int = 0, body: str = "",
    ) -> str:
        """Add a comment to a pull request.

        Requires: GitHub -- Pull requests: Write | GitLab -- api scope

        Args:
            repo_path: Repository path.
            pr_number: PR number.
            body: Comment body (markdown).
        """
        comment = await client.create_pr_comment(repo_path, pr_number, body)
        return str(comment)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_pr_review(
        repo_path: str = "", pr_number: int = 0,
        body: str = "", event: str = "COMMENT",
    ) -> str:
        """Submit a pull request review. Only COMMENT event allowed. GitHub only.

        Requires: GitHub -- Pull requests: Write

        Args:
            repo_path: Repository path.
            pr_number: PR number.
            body: Review body (markdown).
            event: Review event. Must be COMMENT (enforced).
        """
        return await client.create_pr_review(repo_path, pr_number, body, event=event)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_pr_changes(
        repo_path: str = "", pr_number: int = 0,
    ) -> str:
        """Get the diff/changes for a pull request. GitLab only.

        Requires: GitLab -- read_api scope

        Args:
            repo_path: Repository path.
            pr_number: PR number.
        """
        return await client.list_pr_changes(repo_path, pr_number)
