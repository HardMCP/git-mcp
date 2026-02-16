"""Unified search result models."""

from __future__ import annotations

from pydantic import BaseModel


class CodeResult(BaseModel):
    name: str
    path: str
    repo_full_name: str = ""
    score: float = 0.0
    text_matches: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"name: {self.name}\n"
            f"path: {self.path}\n"
            f"repo_full_name: {self.repo_full_name}\n"
            f"score: {self.score}\n"
            f"---\n"
            f"{self.text_matches}\n"
            f"==="
        )
