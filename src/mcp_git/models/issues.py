"""Unified issue models."""

from __future__ import annotations

from mcp_git.models.base import BaseModel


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


class IssueComment(BaseModel):
    id: int
    body: str
    author: str = ""
    created_at: str = ""
