"""Gitea client backed by httpx (BaseHttpClient)."""

from __future__ import annotations

from hardmcp.client import BaseHttpClient
from hardmcp.config import ProviderConfig
from mcp_git.client import GitClient
from hardmcp.models.git import (
    Repo, Branch, FileContent, TreeItem,
    Issue, IssueComment,
    PullRequest, PRFile, PRComment,
    Pipeline, PipelineJob,
    User, Organization,
    CodeResult,
)


class GiteaClient(GitClient, BaseHttpClient):
    """Async HTTP client for the Gitea API v1."""

    def __init__(self, config: ProviderConfig):
        base_url = (config.base_url or "http://localhost:3000").rstrip("/") + "/api/v1"
        GitClient.__init__(self, config)
        BaseHttpClient.__init__(
            self, config, base_url=base_url,
            headers={"Authorization": f"token {config.token}"},
            timeout=30.0,
        )

    @property
    def provider_type(self) -> str:
        return "gitea"

    async def close(self) -> None:
        await self._http.aclose()

    # --- Repos ---

    async def list_repos(
        self, owner: str = "", org: str = "", visibility: str = "all",
        sort: str = "updated", per_page: int = 30, page: int = 1,
    ) -> list[Repo]:
        raise NotImplementedError("TODO: implement gitea list_repos")

    async def get_repo(self, repo_path: str) -> Repo:
        raise NotImplementedError("TODO: implement gitea get_repo")

    async def create_repo(
        self, name: str, description: str = "", private: bool = True,
        auto_init: bool = True, org: str = "",
    ) -> Repo:
        raise NotImplementedError("TODO: implement gitea create_repo")

    async def list_branches(
        self, repo_path: str, per_page: int = 30, page: int = 1,
    ) -> list[Branch]:
        raise NotImplementedError("TODO: implement gitea list_branches")

    async def get_branch(self, repo_path: str, branch: str) -> Branch:
        raise NotImplementedError("TODO: implement gitea get_branch")

    async def create_branch(self, repo_path: str, branch: str, from_ref: str) -> Branch:
        raise NotImplementedError("TODO: implement gitea create_branch")

    async def list_repo_tree(
        self, repo_path: str, path: str = "", ref: str = "",
        per_page: int = 30, page: int = 1,
    ) -> list[TreeItem]:
        raise NotImplementedError("TODO: implement gitea list_repo_tree")

    async def get_file(self, repo_path: str, file_path: str, ref: str = "") -> FileContent:
        raise NotImplementedError("TODO: implement gitea get_file")

    async def create_or_update_file(
        self, repo_path: str, file_path: str, content: str,
        message: str, branch: str = "", sha: str = "",
    ) -> str:
        raise NotImplementedError("TODO: implement gitea create_or_update_file")

    async def compare_branches(self, repo_path: str, base: str, head: str) -> str:
        raise NotImplementedError("TODO: implement gitea compare_branches")

    # --- Issues ---

    async def list_issues(
        self, repo_path: str, state: str = "open", labels: str = "",
        assignee: str = "", sort: str = "created", per_page: int = 30, page: int = 1,
    ) -> list[Issue]:
        raise NotImplementedError("TODO: implement gitea list_issues")

    async def get_issue(self, repo_path: str, issue_id: int) -> Issue:
        raise NotImplementedError("TODO: implement gitea get_issue")

    async def create_issue(
        self, repo_path: str, title: str, body: str = "",
        labels: list[str] | None = None, assignees: list[str] | None = None,
    ) -> Issue:
        raise NotImplementedError("TODO: implement gitea create_issue")

    async def update_issue(
        self, repo_path: str, issue_id: int, title: str = "", body: str = "",
        state: str = "", labels: list[str] | None = None, assignees: list[str] | None = None,
    ) -> Issue:
        raise NotImplementedError("TODO: implement gitea update_issue")

    async def list_issue_comments(
        self, repo_path: str, issue_id: int, per_page: int = 30, page: int = 1,
    ) -> list[IssueComment]:
        raise NotImplementedError("TODO: implement gitea list_issue_comments")

    async def create_issue_comment(self, repo_path: str, issue_id: int, body: str) -> IssueComment:
        raise NotImplementedError("TODO: implement gitea create_issue_comment")

    # --- Pull Requests ---

    async def list_pull_requests(
        self, repo_path: str, state: str = "open", per_page: int = 30, page: int = 1,
    ) -> list[PullRequest]:
        raise NotImplementedError("TODO: implement gitea list_pull_requests")

    async def get_pull_request(self, repo_path: str, pr_id: int) -> PullRequest:
        raise NotImplementedError("TODO: implement gitea get_pull_request")

    async def create_pull_request(
        self, repo_path: str, title: str, source_branch: str,
        target_branch: str = "", body: str = "",
    ) -> PullRequest:
        raise NotImplementedError("TODO: implement gitea create_pull_request")

    async def list_pr_comments(
        self, repo_path: str, pr_id: int, per_page: int = 30, page: int = 1,
    ) -> list[PRComment]:
        raise NotImplementedError("TODO: implement gitea list_pr_comments")

    async def create_pr_comment(self, repo_path: str, pr_id: int, body: str) -> PRComment:
        raise NotImplementedError("TODO: implement gitea create_pr_comment")

    # --- Pipelines / CI ---

    async def list_pipelines(
        self, repo_path: str, ref: str = "", status: str = "",
        per_page: int = 30, page: int = 1,
    ) -> list[Pipeline]:
        raise NotImplementedError("TODO: implement gitea list_pipelines")

    async def get_pipeline(self, repo_path: str, pipeline_id: int) -> Pipeline:
        raise NotImplementedError("TODO: implement gitea get_pipeline")

    # --- Users ---

    async def get_authenticated_user(self) -> User:
        raise NotImplementedError("TODO: implement gitea get_authenticated_user")
