"""GitHub REST API v3 client."""

from __future__ import annotations

import asyncio
import base64
import re
import time
from typing import Any

import httpx

from mcp_git.clients.base import GitClient
from mcp_git.models.repos import Repo, Branch, FileContent, TreeItem
from mcp_git.models.issues import Issue, IssueComment
from mcp_git.models.merge_requests import MergeRequest, MRFile, MRComment
from mcp_git.models.pipelines import Pipeline, PipelineJob
from mcp_git.models.users import User, Organization
from mcp_git.models.search import CodeResult


class GitHubClient(GitClient):
    """Async HTTP client for GitHub REST API v3."""

    def __init__(self, provider_name: str, token: str, base_url: str = "", user: str = ""):
        super().__init__(provider_name, token, base_url, user)
        base = (base_url or "https://api.github.com").rstrip("/")
        self._http = httpx.AsyncClient(
            base_url=base,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            timeout=30.0,
        )

    @property
    def provider_type(self) -> str:
        return "github"

    async def close(self) -> None:
        await self._http.aclose()

    # --- low-level ---

    async def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        for _ in range(3):
            resp = await self._http.request(method, path, **kwargs)
            if resp.status_code == 403:
                remaining = resp.headers.get("x-ratelimit-remaining", "1")
                if remaining == "0":
                    reset = int(resp.headers.get("x-ratelimit-reset", "0"))
                    wait = min(max(reset - int(time.time()), 1), 60)
                    await asyncio.sleep(wait)
                    continue
            if resp.status_code == 429:
                await asyncio.sleep(int(resp.headers.get("Retry-After", "2")))
                continue
            resp.raise_for_status()
            return resp
        resp.raise_for_status()
        return resp

    async def _get(self, path: str, **kwargs) -> Any:
        resp = await self._request("GET", path, **kwargs)
        return resp.json()

    async def _post(self, path: str, **kwargs) -> Any:
        resp = await self._request("POST", path, **kwargs)
        return resp.json() if resp.status_code != 204 else {"status": "ok"}

    async def _put(self, path: str, **kwargs) -> Any:
        resp = await self._request("PUT", path, **kwargs)
        return resp.json() if resp.status_code != 204 else {"status": "ok"}

    async def _patch(self, path: str, **kwargs) -> Any:
        resp = await self._request("PATCH", path, **kwargs)
        return resp.json()

    async def _delete(self, path: str, **kwargs) -> Any:
        resp = await self._request("DELETE", path, **kwargs)
        return resp.json() if resp.status_code != 204 else {"status": "deleted"}

    def _split(self, repo_path: str) -> tuple[str, str]:
        """Split 'owner/repo' into (owner, repo)."""
        parts = repo_path.split("/", 1)
        if len(parts) != 2:
            raise ValueError(f"Expected 'owner/repo' format, got '{repo_path}'")
        return parts[0], parts[1]

    # --- Repos ---

    async def list_repos(
        self, owner: str = "", org: str = "", visibility: str = "all",
        sort: str = "updated", per_page: int = 30, page: int = 1,
    ) -> list[Repo]:
        params: dict = {"type": visibility, "sort": sort, "per_page": min(per_page, 100), "page": page}
        if org:
            data = await self._get(f"/orgs/{org}/repos", params=params)
        elif owner:
            data = await self._get(f"/users/{owner}/repos", params=params)
        else:
            data = await self._get("/user/repos", params=params)
        return [self._map_repo(r) for r in data]

    async def get_repo(self, repo_path: str) -> Repo:
        owner, repo = self._split(repo_path)
        return self._map_repo(await self._get(f"/repos/{owner}/{repo}"))

    async def create_repo(
        self, name: str, description: str = "", private: bool = True,
        auto_init: bool = True, org: str = "",
    ) -> Repo:
        payload = {"name": name, "description": description, "private": private, "auto_init": auto_init}
        if org:
            data = await self._post(f"/orgs/{org}/repos", json=payload)
        else:
            data = await self._post("/user/repos", json=payload)
        return self._map_repo(data)

    async def list_branches(self, repo_path: str, per_page: int = 30, page: int = 1) -> list[Branch]:
        owner, repo = self._split(repo_path)
        data = await self._get(f"/repos/{owner}/{repo}/branches", params={"per_page": min(per_page, 100), "page": page})
        return [Branch(name=b.get("name", ""), sha=(b.get("commit", {}) or {}).get("sha", ""), protected=b.get("protected", False)) for b in data]

    async def get_branch(self, repo_path: str, branch: str) -> Branch:
        owner, repo = self._split(repo_path)
        b = await self._get(f"/repos/{owner}/{repo}/branches/{branch}")
        return Branch(name=b.get("name", ""), sha=(b.get("commit", {}) or {}).get("sha", ""), protected=b.get("protected", False))

    async def create_branch(self, repo_path: str, branch: str, from_ref: str) -> Branch:
        owner, repo = self._split(repo_path)
        ref_data = await self._get(f"/repos/{owner}/{repo}/git/ref/heads/{from_ref}")
        sha = ref_data["object"]["sha"]
        await self._post(f"/repos/{owner}/{repo}/git/refs", json={"ref": f"refs/heads/{branch}", "sha": sha})
        return Branch(name=branch, sha=sha, protected=False)

    async def list_repo_tree(self, repo_path: str, path: str = "", ref: str = "", per_page: int = 30, page: int = 1) -> list[TreeItem]:
        owner, repo = self._split(repo_path)
        params: dict = {}
        if ref:
            params["ref"] = ref
        data = await self._get(f"/repos/{owner}/{repo}/contents/{path}", params=params)
        if isinstance(data, list):
            return [TreeItem(path=i.get("path", i.get("name", "")), type=i.get("type", ""), size=i.get("size"), sha=i.get("sha", "")) for i in data]
        return [TreeItem(path=data.get("path", data.get("name", "")), type=data.get("type", ""), size=data.get("size"), sha=data.get("sha", ""))]

    async def get_file(self, repo_path: str, file_path: str, ref: str = "") -> FileContent:
        owner, repo = self._split(repo_path)
        params: dict = {}
        if ref:
            params["ref"] = ref
        data = await self._get(f"/repos/{owner}/{repo}/contents/{file_path}", params=params)
        content = data.get("content", "")
        encoding = data.get("encoding", "")
        if encoding == "base64" and content:
            content = base64.b64decode(content).decode("utf-8", errors="replace")
            encoding = "utf-8"
        return FileContent(name=data.get("name", ""), path=data.get("path", ""), content=content, encoding=encoding, size=data.get("size", 0), sha=data.get("sha", ""))

    async def create_or_update_file(self, repo_path: str, file_path: str, content: str, message: str, branch: str = "", sha: str = "") -> str:
        owner, repo = self._split(repo_path)
        payload: dict = {"message": message, "content": base64.b64encode(content.encode()).decode()}
        if branch:
            payload["branch"] = branch
        if sha:
            payload["sha"] = sha
        data = await self._put(f"/repos/{owner}/{repo}/contents/{file_path}", json=payload)
        commit = data.get("commit", {})
        return f"===\npath: {file_path}\ncommit_sha: {commit.get('sha', '')}\nmessage: {message}\n==="

    async def compare_branches(self, repo_path: str, base: str, head: str) -> str:
        owner, repo = self._split(repo_path)
        data = await self._get(f"/repos/{owner}/{repo}/compare/{base}...{head}")
        return (
            f"===\nstatus: {data.get('status', '')}\nahead_by: {data.get('ahead_by', 0)}\n"
            f"behind_by: {data.get('behind_by', 0)}\ntotal_commits: {data.get('total_commits', 0)}\n==="
        )

    # --- Issues ---

    async def list_issues(self, repo_path: str, state: str = "open", labels: str = "", assignee: str = "", sort: str = "created", per_page: int = 30, page: int = 1) -> list[Issue]:
        owner, repo = self._split(repo_path)
        params: dict = {"state": state, "sort": sort, "direction": "desc", "per_page": min(per_page, 100), "page": page}
        if labels:
            params["labels"] = labels
        if assignee:
            params["assignee"] = assignee
        data = await self._get(f"/repos/{owner}/{repo}/issues", params=params)
        return [self._map_issue(i) for i in data]

    async def get_issue(self, repo_path: str, issue_id: int) -> Issue:
        owner, repo = self._split(repo_path)
        return self._map_issue(await self._get(f"/repos/{owner}/{repo}/issues/{issue_id}"))

    async def create_issue(self, repo_path: str, title: str, body: str = "", labels: list[str] | None = None, assignees: list[str] | None = None) -> Issue:
        owner, repo = self._split(repo_path)
        payload: dict = {"title": title}
        if body:
            payload["body"] = body
        if labels:
            payload["labels"] = labels
        if assignees:
            payload["assignees"] = assignees
        return self._map_issue(await self._post(f"/repos/{owner}/{repo}/issues", json=payload))

    async def update_issue(self, repo_path: str, issue_id: int, title: str = "", body: str = "", state: str = "", labels: list[str] | None = None, assignees: list[str] | None = None) -> Issue:
        owner, repo = self._split(repo_path)
        payload: dict = {}
        if title:
            payload["title"] = title
        if body:
            payload["body"] = body
        if state:
            payload["state"] = state
        if labels is not None:
            payload["labels"] = labels
        if assignees is not None:
            payload["assignees"] = assignees
        return self._map_issue(await self._patch(f"/repos/{owner}/{repo}/issues/{issue_id}", json=payload))

    async def list_issue_comments(self, repo_path: str, issue_id: int, per_page: int = 30, page: int = 1) -> list[IssueComment]:
        owner, repo = self._split(repo_path)
        data = await self._get(f"/repos/{owner}/{repo}/issues/{issue_id}/comments", params={"per_page": min(per_page, 100), "page": page})
        return [IssueComment(id=c.get("id", 0), body=c.get("body", ""), author=(c.get("user") or {}).get("login", ""), created_at=c.get("created_at", "")) for c in data]

    async def create_issue_comment(self, repo_path: str, issue_id: int, body: str) -> IssueComment:
        owner, repo = self._split(repo_path)
        c = await self._post(f"/repos/{owner}/{repo}/issues/{issue_id}/comments", json={"body": body})
        return IssueComment(id=c.get("id", 0), body=c.get("body", ""), author=(c.get("user") or {}).get("login", ""), created_at=c.get("created_at", ""))

    # --- Merge Requests (PRs) ---

    async def list_merge_requests(self, repo_path: str, state: str = "open", per_page: int = 30, page: int = 1) -> list[MergeRequest]:
        owner, repo = self._split(repo_path)
        data = await self._get(f"/repos/{owner}/{repo}/pulls", params={"state": state, "per_page": min(per_page, 100), "page": page})
        return [self._map_mr(pr) for pr in data]

    async def get_merge_request(self, repo_path: str, mr_id: int) -> MergeRequest:
        owner, repo = self._split(repo_path)
        return self._map_mr(await self._get(f"/repos/{owner}/{repo}/pulls/{mr_id}"))

    async def create_merge_request(self, repo_path: str, title: str, source_branch: str, target_branch: str = "", body: str = "") -> MergeRequest:
        owner, repo = self._split(repo_path)
        payload = {"title": title, "head": source_branch, "base": target_branch or "main", "body": body}
        return self._map_mr(await self._post(f"/repos/{owner}/{repo}/pulls", json=payload))

    async def list_mr_comments(self, repo_path: str, mr_id: int, per_page: int = 30, page: int = 1) -> list[MRComment]:
        owner, repo = self._split(repo_path)
        data = await self._get(f"/repos/{owner}/{repo}/pulls/{mr_id}/comments", params={"per_page": min(per_page, 100), "page": page})
        return [MRComment(id=c.get("id", 0), body=c.get("body", ""), author=(c.get("user") or {}).get("login", ""), created_at=c.get("created_at", "")) for c in data]

    async def create_mr_comment(self, repo_path: str, mr_id: int, body: str) -> MRComment:
        owner, repo = self._split(repo_path)
        c = await self._post(f"/repos/{owner}/{repo}/issues/{mr_id}/comments", json={"body": body})
        return MRComment(id=c.get("id", 0), body=c.get("body", ""), author=(c.get("user") or {}).get("login", ""), created_at=c.get("created_at", ""))

    async def list_mr_files(self, repo_path: str, mr_id: int, per_page: int = 30, page: int = 1) -> list[MRFile]:
        owner, repo = self._split(repo_path)
        data = await self._get(f"/repos/{owner}/{repo}/pulls/{mr_id}/files", params={"per_page": min(per_page, 100), "page": page})
        return [MRFile(filename=f.get("filename", ""), status=f.get("status", ""), additions=f.get("additions", 0), deletions=f.get("deletions", 0), patch=f.get("patch", "")) for f in data]

    async def create_mr_review(self, repo_path: str, mr_id: int, body: str, event: str = "COMMENT") -> str:
        if event.upper() != "COMMENT":
            return "===\nerror: Only COMMENT reviews are allowed. APPROVE and REQUEST_CHANGES are blocked.\n==="
        owner, repo = self._split(repo_path)
        data = await self._post(f"/repos/{owner}/{repo}/pulls/{mr_id}/reviews", json={"body": body, "event": "COMMENT"})
        return f"===\nid: {data.get('id', '')}\nstate: {data.get('state', '')}\n---\n{data.get('body', '')}\n==="

    # --- Pipelines (Actions) ---

    async def list_pipelines(self, repo_path: str, ref: str = "", status: str = "", per_page: int = 30, page: int = 1) -> list[Pipeline]:
        owner, repo = self._split(repo_path)
        params: dict = {"per_page": min(per_page, 100), "page": page}
        if status:
            params["status"] = status
        if ref:
            params["branch"] = ref
        data = await self._get(f"/repos/{owner}/{repo}/actions/runs", params=params)
        runs = data.get("workflow_runs", [])
        return [Pipeline(id=r.get("id", 0), name=r.get("name", ""), status=r.get("status", ""), conclusion=r.get("conclusion", "") or "", ref=r.get("head_branch", ""), created_at=r.get("created_at", ""), web_url=r.get("html_url", "")) for r in runs]

    async def get_pipeline(self, repo_path: str, pipeline_id: int) -> Pipeline:
        owner, repo = self._split(repo_path)
        r = await self._get(f"/repos/{owner}/{repo}/actions/runs/{pipeline_id}")
        return Pipeline(id=r.get("id", 0), name=r.get("name", ""), status=r.get("status", ""), conclusion=r.get("conclusion", "") or "", ref=r.get("head_branch", ""), created_at=r.get("created_at", ""), web_url=r.get("html_url", ""))

    async def list_pipeline_jobs(self, repo_path: str, pipeline_id: int, per_page: int = 30, page: int = 1) -> list[PipelineJob]:
        owner, repo = self._split(repo_path)
        data = await self._get(f"/repos/{owner}/{repo}/actions/runs/{pipeline_id}/jobs", params={"per_page": min(per_page, 100), "page": page})
        jobs = data.get("jobs", [])
        return [PipelineJob(id=j.get("id", 0), name=j.get("name", ""), status=j.get("status", ""), conclusion=j.get("conclusion", "") or "", started_at=j.get("started_at", "") or "", completed_at=j.get("completed_at", "") or "") for j in jobs]

    async def get_job_log(self, repo_path: str, job_id: int) -> str:
        owner, repo = self._split(repo_path)
        resp = await self._request("GET", f"/repos/{owner}/{repo}/actions/jobs/{job_id}/logs")
        return resp.text

    async def retry_pipeline(self, repo_path: str, pipeline_id: int) -> str:
        owner, repo = self._split(repo_path)
        await self._post(f"/repos/{owner}/{repo}/actions/runs/{pipeline_id}/rerun")
        return f"===\nrun_id: {pipeline_id}\nstatus: rerun_requested\n==="

    async def trigger_pipeline(self, repo_path: str, ref: str, inputs: dict[str, str] | None = None) -> Pipeline:
        # GitHub requires a workflow_id — this triggers all dispatchable workflows
        owner, repo = self._split(repo_path)
        # List workflows, trigger each that supports dispatch
        wf_data = await self._get(f"/repos/{owner}/{repo}/actions/workflows", params={"per_page": 100})
        workflows = wf_data.get("workflows", [])
        triggered = None
        for wf in workflows:
            if wf.get("state") == "active":
                payload: dict = {"ref": ref}
                if inputs:
                    payload["inputs"] = inputs
                try:
                    await self._post(f"/repos/{owner}/{repo}/actions/workflows/{wf['id']}/dispatches", json=payload)
                    triggered = wf
                    break
                except httpx.HTTPStatusError:
                    continue
        if triggered:
            return Pipeline(id=triggered["id"], name=triggered.get("name", ""), status="dispatched", ref=ref)
        raise RuntimeError("No dispatchable workflow found")

    # --- Users ---

    async def get_authenticated_user(self) -> User:
        d = await self._get("/user")
        return User(id=d.get("id", 0), username=d.get("login", ""), name=d.get("name", "") or "", email=d.get("email", "") or "", bio=d.get("bio", "") or "", web_url=d.get("html_url", ""))

    async def get_user(self, username: str) -> User:
        d = await self._get(f"/users/{username}")
        return User(id=d.get("id", 0), username=d.get("login", ""), name=d.get("name", "") or "", email=d.get("email", "") or "", bio=d.get("bio", "") or "", web_url=d.get("html_url", ""))

    async def list_organizations(self, username: str = "", per_page: int = 30, page: int = 1) -> list[Organization]:
        params = {"per_page": min(per_page, 100), "page": page}
        if username:
            data = await self._get(f"/users/{username}/orgs", params=params)
        else:
            data = await self._get("/user/orgs", params=params)
        return [Organization(id=o.get("id", 0), name=o.get("login", ""), description=o.get("description", "") or "") for o in data]

    # --- Search ---

    async def search_code(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[CodeResult]]:
        data = await self._get("/search/code", params={"q": query, "per_page": min(per_page, 100), "page": page})
        items = data.get("items", [])
        results = []
        for i in items:
            repo = i.get("repository", {})
            matches = i.get("text_matches", [])
            match_text = "\n".join(m.get("fragment", "") for m in matches if isinstance(m, dict))
            results.append(CodeResult(name=i.get("name", ""), path=i.get("path", ""), repo_full_name=repo.get("full_name", ""), score=i.get("score", 0.0), text_matches=match_text))
        return data.get("total_count", 0), results

    async def search_issues(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[Issue]]:
        data = await self._get("/search/issues", params={"q": query, "per_page": min(per_page, 100), "page": page})
        return data.get("total_count", 0), [self._map_issue(i) for i in data.get("items", [])]

    async def search_repos(self, query: str, per_page: int = 30, page: int = 1) -> tuple[int, list[Repo]]:
        data = await self._get("/search/repositories", params={"q": query, "per_page": min(per_page, 100), "page": page})
        return data.get("total_count", 0), [self._map_repo(r) for r in data.get("items", [])]

    # --- mapping helpers ---

    @staticmethod
    def _map_repo(d: dict) -> Repo:
        return Repo(
            id=d.get("id", 0), name=d.get("name", ""), full_name=d.get("full_name", ""),
            description=d.get("description", "") or "", private=d.get("private", False),
            default_branch=d.get("default_branch", "") or "", language=d.get("language", "") or "",
            stars=d.get("stargazers_count", 0), forks=d.get("forks_count", 0),
            web_url=d.get("html_url", ""), created_at=d.get("created_at", ""),
        )

    @staticmethod
    def _map_issue(d: dict) -> Issue:
        labels = [l["name"] if isinstance(l, dict) else l for l in d.get("labels", [])]
        assignee = d.get("assignee")
        assignee_str = assignee["login"] if isinstance(assignee, dict) and assignee else ""
        return Issue(
            id=d.get("id", 0), number=d.get("number", 0), title=d.get("title", ""),
            body=d.get("body", "") or "", state=d.get("state", "open"), labels=labels,
            assignee=assignee_str, created_at=d.get("created_at", ""), web_url=d.get("html_url", ""),
        )

    @staticmethod
    def _map_mr(d: dict) -> MergeRequest:
        user = d.get("user", {}) or {}
        head = d.get("head", {}) or {}
        base_d = d.get("base", {}) or {}
        return MergeRequest(
            id=d.get("id", 0), number=d.get("number", 0), title=d.get("title", ""),
            body=d.get("body", "") or "", state=d.get("state", "open"),
            source_branch=head.get("ref", ""), target_branch=base_d.get("ref", ""),
            author=user.get("login", ""), created_at=d.get("created_at", ""),
            web_url=d.get("html_url", ""), changed_files=d.get("changed_files"),
            additions=d.get("additions", 0), deletions=d.get("deletions", 0),
        )
