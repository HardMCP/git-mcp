"""Unified repository models."""

from __future__ import annotations

from mcp_git.models.base import BaseModel


class Repo(BaseModel):
    id: int
    name: str
    full_name: str
    description: str = ""
    private: bool = False
    default_branch: str = ""
    language: str = ""
    stars: int = 0
    forks: int = 0
    web_url: str = ""
    created_at: str = ""


class Branch(BaseModel):
    name: str
    sha: str = ""
    protected: bool = False


class FileContent(BaseModel):
    name: str
    path: str
    content: str = ""
    encoding: str = ""
    size: int = 0
    sha: str = ""


class TreeItem(BaseModel):
    path: str
    type: str
    size: int | None = None
    sha: str = ""
