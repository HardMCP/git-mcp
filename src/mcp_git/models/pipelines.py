"""Unified pipeline / CI models."""

from __future__ import annotations

from mcp_git.models.base import BaseModel


class Pipeline(BaseModel):
    id: int
    name: str = ""
    status: str = ""
    conclusion: str = ""
    ref: str = ""
    sha: str = ""
    created_at: str = ""
    web_url: str = ""


class PipelineJob(BaseModel):
    id: int
    name: str = ""
    stage: str = ""
    status: str = ""
    conclusion: str = ""
    started_at: str = ""
    completed_at: str = ""
    duration: float | None = None
    web_url: str = ""
