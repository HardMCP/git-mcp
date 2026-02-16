"""Unified repository models."""

from __future__ import annotations

from pydantic import BaseModel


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

    def to_text(self) -> str:
        return (
            f"===\n"
            f"id: {self.id}\n"
            f"name: {self.name}\n"
            f"full_name: {self.full_name}\n"
            f"description: {self.description}\n"
            f"private: {self.private}\n"
            f"default_branch: {self.default_branch}\n"
            f"language: {self.language}\n"
            f"stars: {self.stars}\n"
            f"forks: {self.forks}\n"
            f"web_url: {self.web_url}\n"
            f"created_at: {self.created_at}\n"
            f"==="
        )


class Branch(BaseModel):
    name: str
    sha: str = ""
    protected: bool = False

    def to_text(self) -> str:
        return (
            f"===\n"
            f"name: {self.name}\n"
            f"sha: {self.sha}\n"
            f"protected: {self.protected}\n"
            f"==="
        )


class FileContent(BaseModel):
    name: str
    path: str
    content: str = ""
    encoding: str = ""
    size: int = 0
    sha: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"name: {self.name}\n"
            f"path: {self.path}\n"
            f"encoding: {self.encoding}\n"
            f"size: {self.size}\n"
            f"sha: {self.sha}\n"
            f"---\n"
            f"{self.content}\n"
            f"==="
        )


class TreeItem(BaseModel):
    path: str
    type: str
    size: int | None = None
    sha: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"path: {self.path}\n"
            f"type: {self.type}\n"
            f"size: {self.size if self.size is not None else ''}\n"
            f"sha: {self.sha}\n"
            f"==="
        )
