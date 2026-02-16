"""Unified search result models."""

from __future__ import annotations

from mcp_git.models.base import BaseModel


class CodeResult(BaseModel):
    name: str
    path: str
    repo_full_name: str = ""
    score: float = 0.0
    text_matches: str = ""
