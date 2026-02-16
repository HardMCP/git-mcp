"""Abstract base class for git provider clients."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from mcp_git.models.repos import Repo, Branch, FileContent, TreeItem
from mcp_git.models.issues import Issue, IssueComment
from mcp_git.models.merge_requests import MergeRequest, MRFile, MRComment
from mcp_git.models.pipelines import Pipeline, PipelineJob
from mcp_git.models.users import User, Organization
from mcp_git.models.search import CodeResult


class GitClient(ABC):
    """Abstract git provider client.

    All provider-specific API mapping happens in the client implementation.
    Methods return unified model objects.
    """

    def __init__(self, provider_name: str, token: str, base_url: str = "", user: str = ""):
        self._provider_name = provider_name
        self._token = token
        self._base_url = base_url
        self._user = user

    @property
    def provider_name(self) -> str:
        return self._provider_name

    @property
    @abstractmethod
    def provider_type(self) -> str:
        """Return provider type string (e.g. 'github', 'gitlab')."""
        ...

    @abstractmethod
    async def close(self) -> None: ...

    # --- Repos ---

    @abstractmethod
    async def list_repos(
        self, owner: str = "", org: str = "", visibility: str = "all",
        sort: str = "updated", per_page: int = 30, page: int = 1,
    ) -> list[Repo]: ...

    @abstractmethod
    async def get_repo(self, repo_path: str) -> Repo: ...

    @abstractmethod
    async def create_repo(
        self, name: str, description: str = "", private: bool = True,
        auto_init: bool = True, org: str = "",
    ) -> Repo: ...

    @abstractmethod
    async def list_branches(
        self, repo_path: str, per_page: int = 30, page: int = 1,
    ) -> list[Branch]: ...

    @abstractmethod
    async def get_branch(self, repo_path: str, branch: str) -> Branch: ...

    @abstractmethod
    async def create_branch(self, repo_path: str, branch: str, from_ref: str) -> Branch: ...

    @abstractmethod
    async def list_repo_tree(
        self, repo_path: str, path: str = "", ref: str = "",
        per_page: int = 30, page: int = 1,
    ) -> list[TreeItem]: ...

    @abstractmethod
    async def get_file(self, repo_path: str, file_path: str, ref: str = "") -> FileContent: ...

    @abstractmethod
    async def create_or_update_file(
        self, repo_path: str, file_path: str, content: str,
        message: str, branch: str = "", sha: str = "",
    ) -> str: ...

    @abstractmethod
    async def compare_branches(self, repo_path: str, base: str, head: str) -> str: ...

    # --- Issues ---

    @abstractmethod
    async def list_issues(
        self, repo_path: str, state: str = "open", labels: str = "",
        assignee: str = "", sort: str = "created", per_page: int = 30, page: int = 1,
    ) -> list[Issue]: ...

    @abstractmethod
    async def get_issue(self, repo_path: str, issue_id: int) -> Issue: ...

    @abstractmethod
    async def create_issue(
        self, repo_path: str, title: str, body: str = "",
        labels: list[str] | None = None, assignees: list[str] | None = None,
    ) -> Issue: ...

    @abstractmethod
    async def update_issue(
        self, repo_path: str, issue_id: int, title: str = "", body: str = "",
        state: str = "", labels: list[str] | None = None, assignees: list[str] | None = None,
    ) -> Issue: ...

    @abstractmethod
    async def list_issue_comments(
        self, repo_path: str, issue_id: int, per_page: int = 30, page: int = 1,
    ) -> list[IssueComment]: ...

    @abstractmethod
    async def create_issue_comment(self, repo_path: str, issue_id: int, body: str) -> IssueComment: ...

    # --- Merge Requests ---

    @abstractmethod
    async def list_merge_requests(
        self, repo_path: str, state: str = "open", per_page: int = 30, page: int = 1,
    ) -> list[MergeRequest]: ...

    @abstractmethod
    async def get_merge_request(self, repo_path: str, mr_id: int) -> MergeRequest: ...

    @abstractmethod
    async def create_merge_request(
        self, repo_path: str, title: str, source_branch: str,
        target_branch: str = "", body: str = "",
    ) -> MergeRequest: ...

    @abstractmethod
    async def list_mr_comments(
        self, repo_path: str, mr_id: int, per_page: int = 30, page: int = 1,
    ) -> list[MRComment]: ...

    @abstractmethod
    async def create_mr_comment(self, repo_path: str, mr_id: int, body: str) -> MRComment: ...

    async def list_mr_files(
        self, repo_path: str, mr_id: int, per_page: int = 30, page: int = 1,
    ) -> list[MRFile]:
        """List files changed in a merge request. Override if supported."""
        raise NotImplementedError(f"{self.provider_type} does not support list_mr_files")

    async def create_mr_review(
        self, repo_path: str, mr_id: int, body: str, event: str = "COMMENT",
    ) -> str:
        """Submit a merge request review. Override if supported."""
        raise NotImplementedError(f"{self.provider_type} does not support create_mr_review")

    async def list_mr_changes(self, repo_path: str, mr_id: int) -> str:
        """Get diff/changes for a merge request. Override if supported."""
        raise NotImplementedError(f"{self.provider_type} does not support list_mr_changes")

    # --- Pipelines / CI ---

    @abstractmethod
    async def list_pipelines(
        self, repo_path: str, ref: str = "", status: str = "",
        per_page: int = 30, page: int = 1,
    ) -> list[Pipeline]: ...

    @abstractmethod
    async def get_pipeline(self, repo_path: str, pipeline_id: int) -> Pipeline: ...

    async def list_pipeline_jobs(
        self, repo_path: str, pipeline_id: int, per_page: int = 30, page: int = 1,
    ) -> list[PipelineJob]:
        raise NotImplementedError(f"{self.provider_type} does not support list_pipeline_jobs")

    async def get_job_log(self, repo_path: str, job_id: int) -> str:
        raise NotImplementedError(f"{self.provider_type} does not support get_job_log")

    async def retry_pipeline(self, repo_path: str, pipeline_id: int) -> str:
        raise NotImplementedError(f"{self.provider_type} does not support retry_pipeline")

    async def cancel_pipeline(self, repo_path: str, pipeline_id: int) -> str:
        raise NotImplementedError(f"{self.provider_type} does not support cancel_pipeline")

    async def trigger_pipeline(
        self, repo_path: str, ref: str, inputs: dict[str, str] | None = None,
    ) -> Pipeline:
        raise NotImplementedError(f"{self.provider_type} does not support trigger_pipeline")

    # --- Users ---

    @abstractmethod
    async def get_authenticated_user(self) -> User: ...

    async def get_user(self, username: str) -> User:
        raise NotImplementedError(f"{self.provider_type} does not support get_user")

    async def list_organizations(self, username: str = "", per_page: int = 30, page: int = 1) -> list[Organization]:
        raise NotImplementedError(f"{self.provider_type} does not support list_organizations")

    # --- Search ---

    async def search_code(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[CodeResult]]:
        raise NotImplementedError(f"{self.provider_type} does not support search_code")

    async def search_issues(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[Issue]]:
        raise NotImplementedError(f"{self.provider_type} does not support search_issues")

    async def search_repos(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[Repo]]:
        raise NotImplementedError(f"{self.provider_type} does not support search_repos")
