"""Unified issue models."""

from __future__ import annotations

from pydantic import BaseModel


class Issue(BaseModel):
    id: int
    number: int  # GitHub number / GitLab iid
    title: str
    body: str = ""
    state: str = "open"
    labels: list[str] = []
    assignee: str = ""
    created_at: str = ""
    web_url: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"id: {self.id}\n"
            f"number: {self.number}\n"
            f"title: {self.title}\n"
            f"state: {self.state}\n"
            f"labels: {', '.join(self.labels)}\n"
            f"assignee: {self.assignee}\n"
            f"created_at: {self.created_at}\n"
            f"web_url: {self.web_url}\n"
            f"---\n"
            f"{self.body}\n"
            f"==="
        )


class IssueComment(BaseModel):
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
