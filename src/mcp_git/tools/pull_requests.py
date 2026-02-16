"""Pull request tools (covers GitHub PRs and GitLab MRs)."""

from __future__ import annotations

from fastmcp import FastMCP

from mcp_git.config import get_client


def register(mcp: FastMCP) -> None:
    """Register pull request tools."""

    @mcp.tool()
    async def list_pull_requests(
        provider: str = "",
        repo_path: str = "",
        state: str = "open",
        per_page: int = 30,
        page: int = 1,
    ) -> str:
        """List pull requests (GitHub PRs / GitLab MRs).

        Requires: GitHub — Pull requests: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            state: Filter by state: open, closed, merged (GitLab), all.
            per_page: Results per page (max 100).
            page: Page number.
        """
        client = get_client(provider)
        prs = await client.list_pull_requests(repo_path, state=state, per_page=per_page, page=page)
        return "\n".join(str(pr) for pr in prs)

    @mcp.tool()
    async def get_pull_request(
        provider: str = "", repo_path: str = "", pr_number: int = 0,
    ) -> str:
        """Get details of a specific pull request.

        Requires: GitHub — Pull requests: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pr_number: PR number (GitHub PR number / GitLab MR IID).
        """
        client = get_client(provider)
        pr = await client.get_pull_request(repo_path, pr_number)
        return str(pr)

    @mcp.tool()
    async def create_pull_request(
        provider: str = "",
        repo_path: str = "",
        title: str = "",
        source_branch: str = "",
        target_branch: str = "",
        body: str = "",
    ) -> str:
        """Create a new pull request.

        Requires: GitHub — Pull requests: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            title: PR title.
            source_branch: Branch containing changes.
            target_branch: Branch to merge into (default: main).
            body: PR description (markdown).
        """
        client = get_client(provider)
        pr = await client.create_pull_request(repo_path, title, source_branch, target_branch=target_branch, body=body)
        return str(pr)

    @mcp.tool()
    async def list_pr_files(
        provider: str = "", repo_path: str = "", pr_number: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List files changed in a pull request. GitHub only.

        Requires: GitHub — Pull requests: Read

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pr_number: PR number.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        files = await client.list_pr_files(repo_path, pr_number, per_page=per_page, page=page)
        return "\n".join(str(f) for f in files)

    @mcp.tool()
    async def list_pr_comments(
        provider: str = "", repo_path: str = "", pr_number: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List comments/notes on a pull request.

        Requires: GitHub — Pull requests: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pr_number: PR number.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        comments = await client.list_pr_comments(repo_path, pr_number, per_page=per_page, page=page)
        return "\n".join(str(c) for c in comments)

    @mcp.tool()
    async def create_pr_comment(
        provider: str = "", repo_path: str = "", pr_number: int = 0, body: str = "",
    ) -> str:
        """Add a comment to a pull request.

        Requires: GitHub — Pull requests: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pr_number: PR number.
            body: Comment body (markdown).
        """
        client = get_client(provider)
        comment = await client.create_pr_comment(repo_path, pr_number, body)
        return str(comment)

    @mcp.tool()
    async def create_pr_review(
        provider: str = "", repo_path: str = "", pr_number: int = 0,
        body: str = "", event: str = "COMMENT",
    ) -> str:
        """Submit a pull request review. Only COMMENT event allowed. GitHub only.

        Requires: GitHub — Pull requests: Write

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pr_number: PR number.
            body: Review body (markdown).
            event: Review event. Must be COMMENT (enforced).
        """
        client = get_client(provider)
        return await client.create_pr_review(repo_path, pr_number, body, event=event)

    @mcp.tool()
    async def list_pr_changes(
        provider: str = "", repo_path: str = "", pr_number: int = 0,
    ) -> str:
        """Get the diff/changes for a pull request. GitLab only.

        Requires: GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pr_number: PR number.
        """
        client = get_client(provider)
        return await client.list_pr_changes(repo_path, pr_number)
