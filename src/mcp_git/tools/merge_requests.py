"""Merge request tools (covers GitHub PRs and GitLab MRs)."""

from __future__ import annotations

from fastmcp import FastMCP

from mcp_git.config import get_client


def register(mcp: FastMCP) -> None:
    """Register merge request tools."""

    @mcp.tool()
    async def list_merge_requests(
        provider: str = "",
        repo_path: str = "",
        state: str = "open",
        per_page: int = 30,
        page: int = 1,
    ) -> str:
        """List merge requests (GitHub PRs / GitLab MRs).

        Requires: GitHub — Pull requests: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            state: Filter by state: open, closed, merged (GitLab), all.
            per_page: Results per page (max 100).
            page: Page number.
        """
        client = get_client(provider)
        mrs = await client.list_merge_requests(repo_path, state=state, per_page=per_page, page=page)
        return "\n".join(mr.to_text() for mr in mrs)

    @mcp.tool()
    async def get_merge_request(
        provider: str = "", repo_path: str = "", mr_number: int = 0,
    ) -> str:
        """Get details of a specific merge request.

        Requires: GitHub — Pull requests: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            mr_number: MR number (GitHub PR number / GitLab MR IID).
        """
        client = get_client(provider)
        mr = await client.get_merge_request(repo_path, mr_number)
        return mr.to_text()

    @mcp.tool()
    async def create_merge_request(
        provider: str = "",
        repo_path: str = "",
        title: str = "",
        source_branch: str = "",
        target_branch: str = "",
        body: str = "",
    ) -> str:
        """Create a new merge request.

        Requires: GitHub — Pull requests: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            title: MR title.
            source_branch: Branch containing changes.
            target_branch: Branch to merge into (default: main).
            body: MR description (markdown).
        """
        client = get_client(provider)
        mr = await client.create_merge_request(repo_path, title, source_branch, target_branch=target_branch, body=body)
        return mr.to_text()

    @mcp.tool()
    async def list_mr_files(
        provider: str = "", repo_path: str = "", mr_number: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List files changed in a merge request. GitHub only.

        Requires: GitHub — Pull requests: Read

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            mr_number: MR number.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        files = await client.list_mr_files(repo_path, mr_number, per_page=per_page, page=page)
        return "\n".join(f.to_text() for f in files)

    @mcp.tool()
    async def list_mr_comments(
        provider: str = "", repo_path: str = "", mr_number: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List comments/notes on a merge request.

        Requires: GitHub — Pull requests: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            mr_number: MR number.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        comments = await client.list_mr_comments(repo_path, mr_number, per_page=per_page, page=page)
        return "\n".join(c.to_text() for c in comments)

    @mcp.tool()
    async def create_mr_comment(
        provider: str = "", repo_path: str = "", mr_number: int = 0, body: str = "",
    ) -> str:
        """Add a comment to a merge request.

        Requires: GitHub — Pull requests: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            mr_number: MR number.
            body: Comment body (markdown).
        """
        client = get_client(provider)
        comment = await client.create_mr_comment(repo_path, mr_number, body)
        return comment.to_text()

    @mcp.tool()
    async def create_mr_review(
        provider: str = "", repo_path: str = "", mr_number: int = 0,
        body: str = "", event: str = "COMMENT",
    ) -> str:
        """Submit a merge request review. Only COMMENT event allowed. GitHub only.

        Requires: GitHub — Pull requests: Write

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            mr_number: MR number.
            body: Review body (markdown).
            event: Review event. Must be COMMENT (enforced).
        """
        client = get_client(provider)
        return await client.create_mr_review(repo_path, mr_number, body, event=event)

    @mcp.tool()
    async def list_mr_changes(
        provider: str = "", repo_path: str = "", mr_number: int = 0,
    ) -> str:
        """Get the diff/changes for a merge request. GitLab only.

        Requires: GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            mr_number: MR number.
        """
        client = get_client(provider)
        return await client.list_mr_changes(repo_path, mr_number)
