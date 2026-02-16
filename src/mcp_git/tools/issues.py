"""Issue tools."""

from __future__ import annotations

from fastmcp import FastMCP

from mcp_git.config import get_client


def register(mcp: FastMCP) -> None:
    """Register issue tools."""

    @mcp.tool()
    async def list_issues(
        provider: str = "",
        repo_path: str = "",
        state: str = "open",
        labels: str = "",
        assignee: str = "",
        sort: str = "created",
        per_page: int = 30,
        page: int = 1,
    ) -> str:
        """List issues in a repository.

        Requires: GitHub — Issues: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            state: Filter by state: open, closed, all.
            labels: Comma-separated list of label names.
            assignee: Filter by assignee username.
            sort: Sort by: created, updated.
            per_page: Results per page (max 100).
            page: Page number.
        """
        client = get_client(provider)
        issues = await client.list_issues(repo_path, state=state, labels=labels, assignee=assignee, sort=sort, per_page=per_page, page=page)
        return "\n".join(i.to_text() for i in issues)

    @mcp.tool()
    async def get_issue(provider: str = "", repo_path: str = "", issue_number: int = 0) -> str:
        """Get details of a specific issue.

        Requires: GitHub — Issues: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            issue_number: Issue number (GitHub) or IID (GitLab).
        """
        client = get_client(provider)
        issue = await client.get_issue(repo_path, issue_number)
        return issue.to_text()

    @mcp.tool()
    async def create_issue(
        provider: str = "",
        repo_path: str = "",
        title: str = "",
        body: str = "",
        labels: list[str] | None = None,
        assignees: list[str] | None = None,
    ) -> str:
        """Create a new issue.

        Requires: GitHub — Issues: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            title: Issue title.
            body: Issue body/description (markdown).
            labels: List of label names.
            assignees: List of usernames to assign.
        """
        client = get_client(provider)
        issue = await client.create_issue(repo_path, title, body=body, labels=labels, assignees=assignees)
        return issue.to_text()

    @mcp.tool()
    async def update_issue(
        provider: str = "",
        repo_path: str = "",
        issue_number: int = 0,
        title: str = "",
        body: str = "",
        state: str = "",
        labels: list[str] | None = None,
        assignees: list[str] | None = None,
    ) -> str:
        """Update an existing issue.

        Requires: GitHub — Issues: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            issue_number: Issue number/IID.
            title: New title (empty = no change).
            body: New body (empty = no change).
            state: New state: open or closed (empty = no change).
            labels: New label list (None = no change).
            assignees: New assignee list (None = no change).
        """
        client = get_client(provider)
        issue = await client.update_issue(repo_path, issue_number, title=title, body=body, state=state, labels=labels, assignees=assignees)
        return issue.to_text()

    @mcp.tool()
    async def list_issue_comments(
        provider: str = "", repo_path: str = "", issue_number: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List comments on an issue.

        Requires: GitHub — Issues: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            issue_number: Issue number/IID.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        comments = await client.list_issue_comments(repo_path, issue_number, per_page=per_page, page=page)
        return "\n".join(c.to_text() for c in comments)

    @mcp.tool()
    async def create_issue_comment(
        provider: str = "", repo_path: str = "", issue_number: int = 0, body: str = "",
    ) -> str:
        """Add a comment to an issue.

        Requires: GitHub — Issues: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            issue_number: Issue number/IID.
            body: Comment body (markdown).
        """
        client = get_client(provider)
        comment = await client.create_issue_comment(repo_path, issue_number, body)
        return comment.to_text()
