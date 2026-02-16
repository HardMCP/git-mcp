"""Unified user models."""

from __future__ import annotations

from pydantic import BaseModel


class User(BaseModel):
    id: int
    username: str
    name: str = ""
    email: str = ""
    bio: str = ""
    web_url: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"id: {self.id}\n"
            f"username: {self.username}\n"
            f"name: {self.name}\n"
            f"email: {self.email}\n"
            f"bio: {self.bio}\n"
            f"web_url: {self.web_url}\n"
            f"==="
        )


class Organization(BaseModel):
    id: int
    name: str
    description: str = ""
    web_url: str = ""

    def to_text(self) -> str:
        return (
            f"===\n"
            f"id: {self.id}\n"
            f"name: {self.name}\n"
            f"description: {self.description}\n"
            f"web_url: {self.web_url}\n"
            f"==="
        )
