"""Unified merge request models (covers GitHub PRs and GitLab MRs)."""

from __future__ import annotations

from pydantic import BaseModel


class MergeRequest(BaseModel):
    id: int
    number: int  # GitHub PR number / GitLab MR iid
    title: str
    body: str = ""
    state: str = "open"
    source_branch: str = ""
    target_branch: str = ""
    author: str = ""
    created_at: str = ""
    web_url: str = ""
    changed_files: int | None = None
    additions: int = 0
    deletions: int = 0

    def to_text(self) -> str:
        return (
            f"===\n"
            f"id: {self.id}\n"
            f"number: {self.number}\n"
            f"title: {self.title}\n"
            f"state: {self.state}\n"
            f"source_branch: {self.source_branch}\n"
            f"target_branch: {self.target_branch}\n"
            f"author: {self.author}\n"
            f"changed_files: {self.changed_files if self.changed_files is not None else ''}\n"
            f"additions: {self.additions}\n"
            f"deletions: {self.deletions}\n"
            f"created_at: {self.created_at}\n"
            f"web_url: {self.web_url}\n"
            f"---\n"
            f"{self.body}\n"
            f"==="
        )


class MRFile(BaseModel):
    filename: str
    status: str = ""
    additions: int = 0
    deletions: int = 0
    patch: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"filename: {self.filename}\n"
            f"status: {self.status}\n"
            f"additions: {self.additions}\n"
            f"deletions: {self.deletions}\n"
            f"---\n"
            f"{self.patch}\n"
            f"==="
        )


class MRComment(BaseModel):
    id: int
    body: str
    author: str = ""
    created_at: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"id: {self.id}\n"
            f"author: {self.author}\n"
            f"created_at: {self.created_at}\n"
            f"---\n"
            f"{self.body}\n"
            f"==="
        )
