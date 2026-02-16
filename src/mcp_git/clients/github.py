"""GitHub client backed by PyGithub."""

from __future__ import annotations

import asyncio
import base64
from typing import Any

from github import Github, GithubException
from github.Repository import Repository as GHRepo
from github.PaginatedList import PaginatedList

from mcp_git.clients.base import GitClient
from mcp_git.models.repos import Repo, Branch, FileContent, TreeItem
from mcp_git.models.issues import Issue, IssueComment
from mcp_git.models.pull_requests import PullRequest, PRFile, PRComment
from mcp_git.models.pipelines import Pipeline, PipelineJob
from mcp_git.models.users import User, Organization
from mcp_git.models.search import CodeResult


class GitHubClient(GitClient):
    """Client wrapper around PyGithub."""

    def __init__(self, provider_name: str, token: str, base_url: str = "", user: str = ""):
        super().__init__(provider_name, token, base_url, user)
        kwargs: dict[str, Any] = {"login_or_token": token}
        if base_url:
            kwargs["base_url"] = base_url.rstrip("/")
        self._gh = Github(**kwargs)

    @property
    def provider_type(self) -> str:
        return "github"

    async def close(self) -> None:
        self._gh.close()

    def _repo(self, repo_path: str) -> GHRepo:
        return self._gh.get_repo(repo_path)

    async def _repo_async(self, repo_path: str) -> GHRepo:
        return await asyncio.to_thread(self._repo, repo_path)

    @staticmethod
    def _paginate(paginated: PaginatedList, per_page: int, page: int) -> list:
        """Extract a page from a PyGithub PaginatedList."""
        start = (page - 1) * per_page
        result = []
        for i, item in enumerate(paginated):
            if i < start:
                continue
            if i >= start + per_page:
                break
            result.append(item)
        return result

    # --- Repos ---

    async def list_repos(
        self, owner: str = "", org: str = "", visibility: str = "all",
        sort: str = "updated", per_page: int = 30, page: int = 1,
    ) -> list[Repo]:
        def _do() -> list[Repo]:
            if org:
                gh_org = self._gh.get_organization(org)
                repos = gh_org.get_repos(type=visibility, sort=sort)
            elif owner:
                gh_user = self._gh.get_user(owner)
                repos = gh_user.get_repos(type=visibility, sort=sort)
            else:
                repos = self._gh.get_user().get_repos(type=visibility, sort=sort)
            return [self._map_repo(r) for r in self._paginate(repos, per_page, page)]
        return await asyncio.to_thread(_do)

    async def get_repo(self, repo_path: str) -> Repo:
        repo = await self._repo_async(repo_path)
        return self._map_repo(repo)

    async def create_repo(
        self, name: str, description: str = "", private: bool = True,
        auto_init: bool = True, org: str = "",
    ) -> Repo:
        def _do() -> Repo:
            data: dict[str, Any] = {"name": name, "description": description, "private": private, "auto_init": auto_init}
            if org:
                gh_org = self._gh.get_organization(org)
                r = gh_org.create_repo(**data)
            else:
                r = self._gh.get_user().create_repo(**data)
            return self._map_repo(r)
        return await asyncio.to_thread(_do)

    async def list_branches(self, repo_path: str, per_page: int = 30, page: int = 1) -> list[Branch]:
        def _do() -> list[Branch]:
            repo = self._repo(repo_path)
            branches = repo.get_branches()
            return [Branch(name=b.name, sha=b.commit.sha if b.commit else "", protected=b.protected) for b in self._paginate(branches, per_page, page)]
        return await asyncio.to_thread(_do)

    async def get_branch(self, repo_path: str, branch: str) -> Branch:
        def _do() -> Branch:
            repo = self._repo(repo_path)
            b = repo.get_branch(branch)
            return Branch(name=b.name, sha=b.commit.sha if b.commit else "", protected=b.protected)
        return await asyncio.to_thread(_do)

    async def create_branch(self, repo_path: str, branch: str, from_ref: str) -> Branch:
        def _do() -> Branch:
            repo = self._repo(repo_path)
            ref = repo.get_git_ref(f"heads/{from_ref}")
            sha = ref.object.sha
            repo.create_git_ref(ref=f"refs/heads/{branch}", sha=sha)
            return Branch(name=branch, sha=sha, protected=False)
        return await asyncio.to_thread(_do)

    async def list_repo_tree(self, repo_path: str, path: str = "", ref: str = "", per_page: int = 30, page: int = 1) -> list[TreeItem]:
        def _do() -> list[TreeItem]:
            repo = self._repo(repo_path)
            kwargs: dict[str, Any] = {}
            if ref:
                kwargs["ref"] = ref
            contents = repo.get_contents(path or "", **kwargs)
            if not isinstance(contents, list):
                contents = [contents]
            start = (page - 1) * per_page
            end = start + per_page
            return [TreeItem(path=c.path, type=c.type, size=c.size, sha=c.sha or "") for c in contents[start:end]]
        return await asyncio.to_thread(_do)

    async def get_file(self, repo_path: str, file_path: str, ref: str = "") -> FileContent:
        def _do() -> FileContent:
            repo = self._repo(repo_path)
            kwargs: dict[str, Any] = {}
            if ref:
                kwargs["ref"] = ref
            f = repo.get_contents(file_path, **kwargs)
            if isinstance(f, list):
                raise ValueError(f"Path '{file_path}' is a directory, not a file")
            content = ""
            encoding = f.encoding or ""
            if f.content:
                if encoding == "base64":
                    content = base64.b64decode(f.content).decode("utf-8", errors="replace")
                    encoding = "utf-8"
                else:
                    content = f.content
            elif f.decoded_content is not None:
                content = f.decoded_content.decode("utf-8", errors="replace")
                encoding = "utf-8"
            return FileContent(name=f.name, path=f.path, content=content, encoding=encoding, size=f.size, sha=f.sha or "")
        return await asyncio.to_thread(_do)

    async def create_or_update_file(self, repo_path: str, file_path: str, content: str, message: str, branch: str = "", sha: str = "") -> str:
        def _do() -> str:
            repo = self._repo(repo_path)
            kwargs: dict[str, Any] = {}
            if branch:
                kwargs["branch"] = branch
            if sha:
                result = repo.update_file(file_path, message, content, sha, **kwargs)
            else:
                result = repo.create_file(file_path, message, content, **kwargs)
            commit_sha = result.get("commit").sha if result.get("commit") else ""
            return f"===\npath: {file_path}\ncommit_sha: {commit_sha}\nmessage: {message}\n==="
        return await asyncio.to_thread(_do)

    async def compare_branches(self, repo_path: str, base: str, head: str) -> str:
        def _do() -> str:
            repo = self._repo(repo_path)
            comparison = repo.compare(base, head)
            return (
                f"===\nstatus: {comparison.status}\nahead_by: {comparison.ahead_by}\n"
                f"behind_by: {comparison.behind_by}\ntotal_commits: {comparison.total_commits}\n==="
            )
        return await asyncio.to_thread(_do)

    # --- Issues ---

    async def list_issues(self, repo_path: str, state: str = "open", labels: str = "", assignee: str = "", sort: str = "created", per_page: int = 30, page: int = 1) -> list[Issue]:
        def _do() -> list[Issue]:
            repo = self._repo(repo_path)
            kwargs: dict[str, Any] = {"state": state, "sort": sort, "direction": "desc"}
            if labels:
                label_objects = [repo.get_label(l.strip()) for l in labels.split(",")]
                kwargs["labels"] = label_objects
            if assignee:
                kwargs["assignee"] = assignee
            issues = repo.get_issues(**kwargs)
            return [self._map_issue(i) for i in self._paginate(issues, per_page, page)]
        return await asyncio.to_thread(_do)

    async def get_issue(self, repo_path: str, issue_id: int) -> Issue:
        def _do() -> Issue:
            repo = self._repo(repo_path)
            return self._map_issue(repo.get_issue(issue_id))
        return await asyncio.to_thread(_do)

    async def create_issue(self, repo_path: str, title: str, body: str = "", labels: list[str] | None = None, assignees: list[str] | None = None) -> Issue:
        def _do() -> Issue:
            repo = self._repo(repo_path)
            kwargs: dict[str, Any] = {"title": title}
            if body:
                kwargs["body"] = body
            if labels:
                kwargs["labels"] = labels
            if assignees:
                kwargs["assignees"] = assignees
            return self._map_issue(repo.create_issue(**kwargs))
        return await asyncio.to_thread(_do)

    async def update_issue(self, repo_path: str, issue_id: int, title: str = "", body: str = "", state: str = "", labels: list[str] | None = None, assignees: list[str] | None = None) -> Issue:
        def _do() -> Issue:
            repo = self._repo(repo_path)
            issue = repo.get_issue(issue_id)
            kwargs: dict[str, Any] = {}
            if title:
                kwargs["title"] = title
            if body:
                kwargs["body"] = body
            if state:
                kwargs["state"] = state
            if labels is not None:
                kwargs["labels"] = labels
            if assignees is not None:
                kwargs["assignees"] = assignees
            issue.edit(**kwargs)
            return self._map_issue(issue)
        return await asyncio.to_thread(_do)

    async def list_issue_comments(self, repo_path: str, issue_id: int, per_page: int = 30, page: int = 1) -> list[IssueComment]:
        def _do() -> list[IssueComment]:
            repo = self._repo(repo_path)
            issue = repo.get_issue(issue_id)
            comments = issue.get_comments()
            return [IssueComment(id=c.id, body=c.body or "", author=c.user.login if c.user else "", created_at=c.created_at.isoformat() if c.created_at else "") for c in self._paginate(comments, per_page, page)]
        return await asyncio.to_thread(_do)

    async def create_issue_comment(self, repo_path: str, issue_id: int, body: str) -> IssueComment:
        def _do() -> IssueComment:
            repo = self._repo(repo_path)
            issue = repo.get_issue(issue_id)
            c = issue.create_comment(body)
            return IssueComment(id=c.id, body=c.body or "", author=c.user.login if c.user else "", created_at=c.created_at.isoformat() if c.created_at else "")
        return await asyncio.to_thread(_do)

    # --- Pull Requests ---

    async def list_pull_requests(self, repo_path: str, state: str = "open", per_page: int = 30, page: int = 1) -> list[PullRequest]:
        def _do() -> list[PullRequest]:
            repo = self._repo(repo_path)
            pulls = repo.get_pulls(state=state)
            return [self._map_pr(pr) for pr in self._paginate(pulls, per_page, page)]
        return await asyncio.to_thread(_do)

    async def get_pull_request(self, repo_path: str, pr_id: int) -> PullRequest:
        def _do() -> PullRequest:
            repo = self._repo(repo_path)
            return self._map_pr(repo.get_pull(pr_id))
        return await asyncio.to_thread(_do)

    async def create_pull_request(self, repo_path: str, title: str, source_branch: str, target_branch: str = "", body: str = "") -> PullRequest:
        def _do() -> PullRequest:
            repo = self._repo(repo_path)
            pr = repo.create_pull(title=title, head=source_branch, base=target_branch or "main", body=body)
            return self._map_pr(pr)
        return await asyncio.to_thread(_do)

    async def list_pr_comments(self, repo_path: str, pr_id: int, per_page: int = 30, page: int = 1) -> list[PRComment]:
        def _do() -> list[PRComment]:
            repo = self._repo(repo_path)
            pr = repo.get_pull(pr_id)
            # Use issue comments (general PR comments) + review comments
            issue_comments = pr.get_issue_comments()
            return [PRComment(id=c.id, body=c.body or "", author=c.user.login if c.user else "", created_at=c.created_at.isoformat() if c.created_at else "") for c in self._paginate(issue_comments, per_page, page)]
        return await asyncio.to_thread(_do)

    async def create_pr_comment(self, repo_path: str, pr_id: int, body: str) -> PRComment:
        def _do() -> PRComment:
            repo = self._repo(repo_path)
            # PR comments go through the issues API
            issue = repo.get_issue(pr_id)
            c = issue.create_comment(body)
            return PRComment(id=c.id, body=c.body or "", author=c.user.login if c.user else "", created_at=c.created_at.isoformat() if c.created_at else "")
        return await asyncio.to_thread(_do)

    async def list_pr_files(self, repo_path: str, pr_id: int, per_page: int = 30, page: int = 1) -> list[PRFile]:
        def _do() -> list[PRFile]:
            repo = self._repo(repo_path)
            pr = repo.get_pull(pr_id)
            files = pr.get_files()
            return [PRFile(filename=f.filename, status=f.status or "", additions=f.additions, deletions=f.deletions, patch=f.patch or "") for f in self._paginate(files, per_page, page)]
        return await asyncio.to_thread(_do)

    async def create_pr_review(self, repo_path: str, pr_id: int, body: str, event: str = "COMMENT") -> str:
        if event.upper() != "COMMENT":
            return "===\nerror: Only COMMENT reviews are allowed. APPROVE and REQUEST_CHANGES are blocked.\n==="
        def _do() -> str:
            repo = self._repo(repo_path)
            pr = repo.get_pull(pr_id)
            review = pr.create_review(body=body, event="COMMENT")
            return f"===\nid: {review.id}\nstate: {review.state}\n---\n{review.body}\n==="
        return await asyncio.to_thread(_do)

    # --- Pipelines (Actions) ---

    async def list_pipelines(self, repo_path: str, ref: str = "", status: str = "", per_page: int = 30, page: int = 1) -> list[Pipeline]:
        def _do() -> list[Pipeline]:
            repo = self._repo(repo_path)
            kwargs: dict[str, Any] = {}
            if status:
                kwargs["status"] = status
            if ref:
                kwargs["branch"] = ref
            runs = repo.get_workflow_runs(**kwargs)
            return [Pipeline(
                id=r.id, name=r.name or "", status=r.status or "",
                conclusion=r.conclusion or "", ref=r.head_branch or "",
                created_at=r.created_at.isoformat() if r.created_at else "",
                web_url=r.html_url or "",
            ) for r in self._paginate(runs, per_page, page)]
        return await asyncio.to_thread(_do)

    async def get_pipeline(self, repo_path: str, pipeline_id: int) -> Pipeline:
        def _do() -> Pipeline:
            repo = self._repo(repo_path)
            r = repo.get_workflow_run(pipeline_id)
            return Pipeline(
                id=r.id, name=r.name or "", status=r.status or "",
                conclusion=r.conclusion or "", ref=r.head_branch or "",
                created_at=r.created_at.isoformat() if r.created_at else "",
                web_url=r.html_url or "",
            )
        return await asyncio.to_thread(_do)

    async def list_pipeline_jobs(self, repo_path: str, pipeline_id: int, per_page: int = 30, page: int = 1) -> list[PipelineJob]:
        def _do() -> list[PipelineJob]:
            repo = self._repo(repo_path)
            run = repo.get_workflow_run(pipeline_id)
            jobs = run.jobs()
            return [PipelineJob(
                id=j.id, name=j.name or "", status=j.status or "",
                conclusion=j.conclusion or "",
                started_at=j.started_at.isoformat() if j.started_at else "",
                completed_at=j.completed_at.isoformat() if j.completed_at else "",
            ) for j in self._paginate(jobs, per_page, page)]
        return await asyncio.to_thread(_do)

    async def get_job_log(self, repo_path: str, job_id: int) -> str:
        def _do() -> str:
            repo = self._repo(repo_path)
            # PyGithub doesn't have a direct job log method; use the raw URL
            import requests
            url = f"{repo.url}/actions/jobs/{job_id}/logs"
            headers = {"Authorization": f"Bearer {self._token}", "Accept": "application/vnd.github+json"}
            resp = requests.get(url, headers=headers, allow_redirects=True, timeout=30)
            resp.raise_for_status()
            return resp.text
        return await asyncio.to_thread(_do)

    async def retry_pipeline(self, repo_path: str, pipeline_id: int) -> str:
        def _do() -> str:
            repo = self._repo(repo_path)
            run = repo.get_workflow_run(pipeline_id)
            run.rerun()
            return f"===\nrun_id: {pipeline_id}\nstatus: rerun_requested\n==="
        return await asyncio.to_thread(_do)

    async def trigger_pipeline(self, repo_path: str, ref: str, inputs: dict[str, str] | None = None) -> Pipeline:
        def _do() -> Pipeline:
            repo = self._repo(repo_path)
            workflows = repo.get_workflows()
            for wf in workflows:
                if wf.state == "active":
                    try:
                        wf.create_dispatch(ref=ref, inputs=inputs or {})
                        return Pipeline(id=wf.id, name=wf.name or "", status="dispatched", ref=ref)
                    except GithubException:
                        continue
            raise RuntimeError("No dispatchable workflow found")
        return await asyncio.to_thread(_do)

    # --- Users ---

    async def get_authenticated_user(self) -> User:
        def _do() -> User:
            u = self._gh.get_user()
            return User(id=u.id, username=u.login, name=u.name or "", email=u.email or "", bio=u.bio or "", web_url=u.html_url or "")
        return await asyncio.to_thread(_do)

    async def get_user(self, username: str) -> User:
        def _do() -> User:
            u = self._gh.get_user(username)
            return User(id=u.id, username=u.login, name=u.name or "", email=u.email or "", bio=u.bio or "", web_url=u.html_url or "")
        return await asyncio.to_thread(_do)

    async def list_organizations(self, username: str = "", per_page: int = 30, page: int = 1) -> list[Organization]:
        def _do() -> list[Organization]:
            if username:
                user = self._gh.get_user(username)
            else:
                user = self._gh.get_user()
            orgs = user.get_orgs()
            return [Organization(id=o.id, name=o.login, description=o.description or "") for o in self._paginate(orgs, per_page, page)]
        return await asyncio.to_thread(_do)

    # --- Search ---

    async def search_code(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[CodeResult]]:
        def _do() -> tuple[int, list[CodeResult]]:
            results = self._gh.search_code(query)
            total = results.totalCount
            items = self._paginate(results, per_page, page)
            return total, [CodeResult(
                name=r.name, path=r.path,
                repo_full_name=r.repository.full_name if r.repository else "",
                score=0.0,
            ) for r in items]
        return await asyncio.to_thread(_do)

    async def search_issues(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[Issue]]:
        def _do() -> tuple[int, list[Issue]]:
            results = self._gh.search_issues(query)
            total = results.totalCount
            items = self._paginate(results, per_page, page)
            return total, [self._map_issue(i) for i in items]
        return await asyncio.to_thread(_do)

    async def search_repos(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[Repo]]:
        def _do() -> tuple[int, list[Repo]]:
            results = self._gh.search_repositories(query)
            total = results.totalCount
            items = self._paginate(results, per_page, page)
            return total, [self._map_repo(r) for r in items]
        return await asyncio.to_thread(_do)

    # --- mapping helpers ---

    @staticmethod
    def _map_repo(r: Any) -> Repo:
        """Map a PyGithub Repository object to our Repo model."""
        if isinstance(r, dict):
            # Shouldn't happen with PyGithub but defensive
            return Repo(id=r.get("id", 0), name=r.get("name", ""), full_name=r.get("full_name", ""))
        return Repo(
            id=r.id, name=r.name, full_name=r.full_name,
            description=r.description or "", private=r.private,
            default_branch=r.default_branch or "", language=r.language or "",
            stars=r.stargazers_count, forks=r.forks_count,
            web_url=r.html_url or "", created_at=r.created_at.isoformat() if r.created_at else "",
        )

    @staticmethod
    def _map_issue(i: Any) -> Issue:
        """Map a PyGithub Issue object to our Issue model."""
        if isinstance(i, dict):
            return Issue(id=i.get("id", 0), number=i.get("number", 0), title=i.get("title", ""))
        labels = [l.name for l in (i.labels or [])]
        assignee_str = i.assignee.login if i.assignee else ""
        return Issue(
            id=i.id, number=i.number, title=i.title,
            body=i.body or "", state=i.state or "open", labels=labels,
            assignee=assignee_str,
            created_at=i.created_at.isoformat() if i.created_at else "",
            web_url=i.html_url or "",
        )

    @staticmethod
    def _map_pr(pr: Any) -> PullRequest:
        """Map a PyGithub PullRequest object to our PullRequest model."""
        return PullRequest(
            id=pr.id, number=pr.number, title=pr.title,
            body=pr.body or "", state=pr.state or "open",
            source_branch=pr.head.ref if pr.head else "",
            target_branch=pr.base.ref if pr.base else "",
            author=pr.user.login if pr.user else "",
            created_at=pr.created_at.isoformat() if pr.created_at else "",
            web_url=pr.html_url or "",
            changed_files=pr.changed_files,
            additions=pr.additions, deletions=pr.deletions,
        )
