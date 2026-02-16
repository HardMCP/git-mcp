"""Unified pipeline / CI models."""

from __future__ import annotations

from pydantic import BaseModel


class Pipeline(BaseModel):
    id: int
    name: str = ""
    status: str = ""
    conclusion: str = ""
    ref: str = ""
    sha: str = ""
    created_at: str = ""
    web_url: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"id: {self.id}\n"
            f"name: {self.name}\n"
            f"status: {self.status}\n"
            f"conclusion: {self.conclusion}\n"
            f"ref: {self.ref}\n"
            f"sha: {self.sha}\n"
            f"created_at: {self.created_at}\n"
            f"web_url: {self.web_url}\n"
            f"==="
        )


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

    def to_text(self) -> str:
        return (
            f"===\n"
            f"id: {self.id}\n"
            f"name: {self.name}\n"
            f"stage: {self.stage}\n"
            f"status: {self.status}\n"
            f"conclusion: {self.conclusion}\n"
            f"started_at: {self.started_at}\n"
            f"completed_at: {self.completed_at}\n"
            f"duration: {self.duration if self.duration is not None else ''}\n"
            f"web_url: {self.web_url}\n"
            f"==="
        )
