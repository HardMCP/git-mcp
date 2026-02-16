"""GitLab client backed by python-gitlab."""

from __future__ import annotations

import asyncio
import base64
from typing import Any

import gitlab as gl

from mcp_git.clients.base import GitClient
from mcp_git.models.repos import Repo, Branch, FileContent, TreeItem
from mcp_git.models.issues import Issue, IssueComment
from mcp_git.models.merge_requests import MergeRequest, MRComment
from mcp_git.models.pipelines import Pipeline, PipelineJob
from mcp_git.models.users import User, Organization


class GitLabClient(GitClient):
    """Client wrapper around python-gitlab."""

    def __init__(self, provider_name: str, token: str, base_url: str = "", user: str = ""):
        super().__init__(provider_name, token, base_url, user)
        url = (base_url or "https://gitlab.com").rstrip("/")
        self._gl = gl.Gitlab(url=url, private_token=token)

    @property
    def provider_type(self) -> str:
        return "gitlab"

    async def close(self) -> None:
        self._gl.session.close()

    def _get_project(self, project_path: str) -> Any:
        """Get a python-gitlab project object (sync)."""
        pid: str | int = int(project_path) if project_path.isdigit() else project_path
        return self._gl.projects.get(pid)

    async def _get_project_async(self, project_path: str) -> Any:
        return await asyncio.to_thread(self._get_project, project_path)

    # --- Repos (Projects) ---

    async def list_repos(
        self, owner: str = "", org: str = "", visibility: str = "all",
        sort: str = "updated", per_page: int = 30, page: int = 1,
    ) -> list[Repo]:
        kwargs: dict = {"per_page": min(per_page, 100), "page": page}
        if owner or self._user:
            kwargs["owned"] = True
        if org:
            kwargs["membership"] = True
        if visibility != "all":
            kwargs["visibility"] = "private" if visibility == "private" else "public"
        projects = await asyncio.to_thread(self._gl.projects.list, **kwargs)
        return [self._map_repo(p.attributes) for p in projects]

    async def get_repo(self, repo_path: str) -> Repo:
        p = await self._get_project_async(repo_path)
        return self._map_repo(p.attributes)

    async def create_repo(
        self, name: str, description: str = "", private: bool = True,
        auto_init: bool = True, org: str = "",
    ) -> Repo:
        data: dict = {
            "name": name, "description": description,
            "visibility": "private" if private else "public",
            "initialize_with_readme": auto_init,
        }
        p = await asyncio.to_thread(self._gl.projects.create, data)
        return self._map_repo(p.attributes)

    async def list_branches(self, repo_path: str, per_page: int = 30, page: int = 1) -> list[Branch]:
        p = await self._get_project_async(repo_path)
        branches = await asyncio.to_thread(p.branches.list, per_page=per_page, page=page)
        return [Branch(name=b.attributes.get("name", ""), sha=(b.attributes.get("commit", {}) or {}).get("id", ""), protected=b.attributes.get("protected", False)) for b in branches]

    async def get_branch(self, repo_path: str, branch: str) -> Branch:
        p = await self._get_project_async(repo_path)
        b = await asyncio.to_thread(p.branches.get, branch)
        return Branch(name=b.attributes.get("name", ""), sha=(b.attributes.get("commit", {}) or {}).get("id", ""), protected=b.attributes.get("protected", False))

    async def create_branch(self, repo_path: str, branch: str, from_ref: str) -> Branch:
        p = await self._get_project_async(repo_path)
        b = await asyncio.to_thread(p.branches.create, {"branch": branch, "ref": from_ref})
        return Branch(name=b.attributes.get("name", ""), sha=(b.attributes.get("commit", {}) or {}).get("id", ""), protected=False)

    async def list_repo_tree(self, repo_path: str, path: str = "", ref: str = "", per_page: int = 30, page: int = 1) -> list[TreeItem]:
        p = await self._get_project_async(repo_path)
        kwargs: dict = {"per_page": per_page, "page": page}
        if path:
            kwargs["path"] = path
        if ref:
            kwargs["ref"] = ref
        items = await asyncio.to_thread(p.repository_tree, **kwargs)
        return [TreeItem(path=t.get("path", ""), type=t.get("type", ""), sha=t.get("id", "")) for t in items]

    async def get_file(self, repo_path: str, file_path: str, ref: str = "") -> FileContent:
        p = await self._get_project_async(repo_path)
        f = await asyncio.to_thread(p.files.get, file_path, ref=ref or "main")
        d = f.attributes
        content = d.get("content", "")
        encoding = d.get("encoding", "")
        if encoding == "base64" and content:
            try:
                content = base64.b64decode(content).decode("utf-8")
                encoding = "utf-8"
            except UnicodeDecodeError:
                content = "(binary file)"
        return FileContent(name=d.get("file_name", ""), path=d.get("file_path", ""), content=content, encoding=encoding, size=d.get("size", 0), sha=d.get("last_commit_id", ""))

    async def create_or_update_file(self, repo_path: str, file_path: str, content: str, message: str, branch: str = "", sha: str = "") -> str:
        p = await self._get_project_async(repo_path)
        data = {"file_path": file_path, "branch": branch or "main", "content": content, "commit_message": message}
        try:
            await asyncio.to_thread(p.files.create, data)
            action = "created"
        except Exception:
            f = await asyncio.to_thread(p.files.get, file_path, ref=branch or "main")
            f.content = content
            f.commit_message = message
            await asyncio.to_thread(f.save, branch=branch or "main")
            action = "updated"
        return f"===\npath: {file_path}\naction: {action}\nmessage: {message}\n==="

    async def compare_branches(self, repo_path: str, base: str, head: str) -> str:
        p = await self._get_project_async(repo_path)
        result = await asyncio.to_thread(p.repository_compare, base, head)
        commits = result.get("commits", [])
        diffs = result.get("diffs", [])
        return f"===\ntotal_commits: {len(commits)}\ntotal_diffs: {len(diffs)}\n==="

    # --- Issues ---

    async def list_issues(self, repo_path: str, state: str = "open", labels: str = "", assignee: str = "", sort: str = "created", per_page: int = 30, page: int = 1) -> list[Issue]:
        p = await self._get_project_async(repo_path)
        # GitLab uses "opened" not "open"
        gl_state = "opened" if state == "open" else state
        kwargs: dict = {"state": gl_state, "per_page": per_page, "page": page}
        if labels:
            kwargs["labels"] = labels.split(",")
        if assignee:
            kwargs["assignee_username"] = assignee
        issues = await asyncio.to_thread(p.issues.list, **kwargs)
        return [self._map_issue(i.attributes) for i in issues]

    async def get_issue(self, repo_path: str, issue_id: int) -> Issue:
        p = await self._get_project_async(repo_path)
        issue = await asyncio.to_thread(p.issues.get, issue_id)
        return self._map_issue(issue.attributes)

    async def create_issue(self, repo_path: str, title: str, body: str = "", labels: list[str] | None = None, assignees: list[str] | None = None) -> Issue:
        p = await self._get_project_async(repo_path)
        data: dict = {"title": title}
        if body:
            data["description"] = body
        if labels:
            data["labels"] = ",".join(labels)
        issue = await asyncio.to_thread(p.issues.create, data)
        return self._map_issue(issue.attributes)

    async def update_issue(self, repo_path: str, issue_id: int, title: str = "", body: str = "", state: str = "", labels: list[str] | None = None, assignees: list[str] | None = None) -> Issue:
        p = await self._get_project_async(repo_path)
        issue = await asyncio.to_thread(p.issues.get, issue_id)
        if title:
            issue.title = title
        if body:
            issue.description = body
        if state:
            issue.state_event = "close" if state == "closed" else "reopen"
        if labels is not None:
            issue.labels = labels
        await asyncio.to_thread(issue.save)
        return self._map_issue(issue.attributes)

    async def list_issue_comments(self, repo_path: str, issue_id: int, per_page: int = 30, page: int = 1) -> list[IssueComment]:
        p = await self._get_project_async(repo_path)
        issue = await asyncio.to_thread(p.issues.get, issue_id)
        notes = await asyncio.to_thread(issue.notes.list, per_page=per_page, page=page)
        return [IssueComment(id=n.attributes.get("id", 0), body=n.attributes.get("body", ""), author=(n.attributes.get("author") or {}).get("username", ""), created_at=n.attributes.get("created_at", "")) for n in notes]

    async def create_issue_comment(self, repo_path: str, issue_id: int, body: str) -> IssueComment:
        p = await self._get_project_async(repo_path)
        issue = await asyncio.to_thread(p.issues.get, issue_id)
        note = await asyncio.to_thread(issue.notes.create, {"body": body})
        return IssueComment(id=note.attributes.get("id", 0), body=note.attributes.get("body", ""), author=(note.attributes.get("author") or {}).get("username", ""), created_at=note.attributes.get("created_at", ""))

    # --- Merge Requests ---

    async def list_merge_requests(self, repo_path: str, state: str = "open", per_page: int = 30, page: int = 1) -> list[MergeRequest]:
        p = await self._get_project_async(repo_path)
        gl_state = "opened" if state == "open" else state
        mrs = await asyncio.to_thread(p.mergerequests.list, state=gl_state, per_page=per_page, page=page)
        return [self._map_mr(mr.attributes) for mr in mrs]

    async def get_merge_request(self, repo_path: str, mr_id: int) -> MergeRequest:
        p = await self._get_project_async(repo_path)
        mr = await asyncio.to_thread(p.mergerequests.get, mr_id)
        return self._map_mr(mr.attributes)

    async def create_merge_request(self, repo_path: str, title: str, source_branch: str, target_branch: str = "", body: str = "") -> MergeRequest:
        p = await self._get_project_async(repo_path)
        data = {"source_branch": source_branch, "target_branch": target_branch or "main", "title": title, "description": body}
        mr = await asyncio.to_thread(p.mergerequests.create, data)
        return self._map_mr(mr.attributes)

    async def list_mr_comments(self, repo_path: str, mr_id: int, per_page: int = 30, page: int = 1) -> list[MRComment]:
        p = await self._get_project_async(repo_path)
        mr = await asyncio.to_thread(p.mergerequests.get, mr_id)
        notes = await asyncio.to_thread(mr.notes.list, per_page=per_page, page=page)
        return [MRComment(id=n.attributes.get("id", 0), body=n.attributes.get("body", ""), author=(n.attributes.get("author") or {}).get("username", ""), created_at=n.attributes.get("created_at", "")) for n in notes]

    async def create_mr_comment(self, repo_path: str, mr_id: int, body: str) -> MRComment:
        p = await self._get_project_async(repo_path)
        mr = await asyncio.to_thread(p.mergerequests.get, mr_id)
        note = await asyncio.to_thread(mr.notes.create, {"body": body})
        return MRComment(id=note.attributes.get("id", 0), body=note.attributes.get("body", ""), author=(note.attributes.get("author") or {}).get("username", ""), created_at=note.attributes.get("created_at", ""))

    async def list_mr_changes(self, repo_path: str, mr_id: int) -> str:
        p = await self._get_project_async(repo_path)
        mr = await asyncio.to_thread(p.mergerequests.get, mr_id)
        changes_data = await asyncio.to_thread(mr.changes)
        changes = changes_data.get("changes", [])
        parts = []
        for c in changes:
            parts.append(f"--- {c.get('old_path', '')}\n+++ {c.get('new_path', '')}\n{c.get('diff', '')}")
        return "\n".join(parts)

    # --- Pipelines ---

    async def list_pipelines(self, repo_path: str, ref: str = "", status: str = "", per_page: int = 30, page: int = 1) -> list[Pipeline]:
        p = await self._get_project_async(repo_path)
        kwargs: dict = {"per_page": per_page, "page": page}
        if ref:
            kwargs["ref"] = ref
        if status:
            kwargs["status"] = status
        pipelines = await asyncio.to_thread(p.pipelines.list, **kwargs)
        return [self._map_pipeline(pl.attributes) for pl in pipelines]

    async def get_pipeline(self, repo_path: str, pipeline_id: int) -> Pipeline:
        p = await self._get_project_async(repo_path)
        pl = await asyncio.to_thread(p.pipelines.get, pipeline_id)
        return self._map_pipeline(pl.attributes)

    async def list_pipeline_jobs(self, repo_path: str, pipeline_id: int, per_page: int = 30, page: int = 1) -> list[PipelineJob]:
        p = await self._get_project_async(repo_path)
        pl = await asyncio.to_thread(p.pipelines.get, pipeline_id)
        jobs = await asyncio.to_thread(pl.jobs.list, per_page=per_page, page=page)
        return [PipelineJob(id=j.attributes.get("id", 0), name=j.attributes.get("name", ""), stage=j.attributes.get("stage", ""), status=j.attributes.get("status", ""), duration=j.attributes.get("duration"), web_url=j.attributes.get("web_url", "")) for j in jobs]

    async def get_job_log(self, repo_path: str, job_id: int) -> str:
        p = await self._get_project_async(repo_path)
        job = await asyncio.to_thread(p.jobs.get, job_id)
        text = await asyncio.to_thread(job.trace)
        if isinstance(text, bytes):
            text = text.decode("utf-8", errors="replace")
        if len(text) > 100_000:
            text = "(truncated)...\n" + text[-100_000:]
        return text

    async def retry_pipeline(self, repo_path: str, pipeline_id: int) -> str:
        p = await self._get_project_async(repo_path)
        pl = await asyncio.to_thread(p.pipelines.get, pipeline_id)
        await asyncio.to_thread(pl.retry)
        return f"===\npipeline_id: {pipeline_id}\nstatus: retried\n==="

    async def cancel_pipeline(self, repo_path: str, pipeline_id: int) -> str:
        p = await self._get_project_async(repo_path)
        pl = await asyncio.to_thread(p.pipelines.get, pipeline_id)
        await asyncio.to_thread(pl.cancel)
        return f"===\npipeline_id: {pipeline_id}\nstatus: cancelled\n==="

    async def trigger_pipeline(self, repo_path: str, ref: str, inputs: dict[str, str] | None = None) -> Pipeline:
        p = await self._get_project_async(repo_path)
        data: dict = {"ref": ref}
        if inputs:
            data["variables"] = [{"key": k, "value": v} for k, v in inputs.items()]
        pl = await asyncio.to_thread(p.pipelines.create, data)
        return self._map_pipeline(pl.attributes)

    # --- Users ---

    async def get_authenticated_user(self) -> User:
        await asyncio.to_thread(self._gl.auth)
        d = self._gl.user.attributes
        return User(id=d.get("id", 0), username=d.get("username", ""), name=d.get("name", "") or "", email=d.get("email", "") or "", web_url=d.get("web_url", ""))

    async def list_organizations(self, username: str = "", per_page: int = 30, page: int = 1) -> list[Organization]:
        kwargs: dict = {"per_page": per_page, "page": page}
        groups = await asyncio.to_thread(self._gl.groups.list, **kwargs)
        return [Organization(id=g.attributes.get("id", 0), name=g.attributes.get("name", ""), description=g.attributes.get("description", "") or "", web_url=g.attributes.get("web_url", "")) for g in groups]

    # --- mapping helpers ---

    @staticmethod
    def _map_repo(d: dict) -> Repo:
        vis = d.get("visibility", "")
        return Repo(
            id=d.get("id", 0), name=d.get("name", ""),
            full_name=d.get("path_with_namespace", ""),
            description=d.get("description", "") or "",
            private=vis == "private",
            default_branch=d.get("default_branch", "") or "",
            web_url=d.get("web_url", ""), created_at=d.get("created_at", ""),
        )

    @staticmethod
    def _map_issue(d: dict) -> Issue:
        assignee = d.get("assignee") or {}
        assignee_str = assignee.get("username", "") if isinstance(assignee, dict) else ""
        state = d.get("state", "")
        # Normalize GitLab "opened" → "open"
        if state == "opened":
            state = "open"
        return Issue(
            id=d.get("id", 0), number=d.get("iid", 0), title=d.get("title", ""),
            body=d.get("description", "") or "", state=state,
            labels=d.get("labels", []), assignee=assignee_str,
            created_at=d.get("created_at", ""), web_url=d.get("web_url", ""),
        )

    @staticmethod
    def _map_mr(d: dict) -> MergeRequest:
        author = d.get("author") or {}
        author_str = author.get("username", "") if isinstance(author, dict) else ""
        state = d.get("state", "")
        if state == "opened":
            state = "open"
        changes = d.get("changes_count")
        return MergeRequest(
            id=d.get("id", 0), number=d.get("iid", 0), title=d.get("title", ""),
            body=d.get("description", "") or "", state=state,
            source_branch=d.get("source_branch", ""), target_branch=d.get("target_branch", ""),
            author=author_str, created_at=d.get("created_at", ""),
            web_url=d.get("web_url", ""),
            changed_files=int(changes) if changes is not None else None,
        )

    @staticmethod
    def _map_pipeline(d: dict) -> Pipeline:
        return Pipeline(
            id=d.get("id", 0), status=d.get("status", ""),
            ref=d.get("ref", ""), sha=d.get("sha", ""),
            created_at=d.get("created_at", ""), web_url=d.get("web_url", ""),
        )
