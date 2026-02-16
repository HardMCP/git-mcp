"""Unified user models."""

from __future__ import annotations

from mcp_git.models.base import BaseModel


class User(BaseModel):
    id: int
    username: str
    name: str = ""
    email: str = ""
    bio: str = ""
    web_url: str = ""


class Organization(BaseModel):
    id: int
    name: str
    description: str = ""
    web_url: str = ""
