"""Configuration — multi-provider env-based config.

Env pattern: GIT_PROVIDER__{NAME}__{FIELD}=value

Fields per provider:
  type   — github | gitlab  (required)
  url    — base URL (optional, has defaults)
  token  — personal access token (required)
  user   — username hint (optional)
"""

from __future__ import annotations

import os
import re
from typing import Any

from mcp_git.clients.base import GitClient

# Populated at startup by server lifespan
_clients: dict[str, GitClient] = {}
_default_provider: str = ""


def parse_providers(prefix: str = "GIT_PROVIDER") -> dict[str, dict[str, Any]]:
    """Parse {PREFIX}__{NAME}__{FIELD} env vars into named config dicts."""
    pattern = re.compile(rf"^{prefix}__(\w+)__(\w+)$", re.IGNORECASE)
    providers: dict[str, dict[str, Any]] = {}
    for key, value in os.environ.items():
        m = pattern.match(key)
        if m:
            name = m.group(1).lower()
            field = m.group(2).lower()
            providers.setdefault(name, {})[field] = value
    return providers


def build_clients() -> dict[str, GitClient]:
    """Instantiate clients from env config. Returns name→client map."""
    from mcp_git.clients.github import GitHubClient
    from mcp_git.clients.gitlab import GitLabClient

    registry: dict[str, type[GitClient]] = {
        "github": GitHubClient,
        "gitlab": GitLabClient,
    }

    providers = parse_providers()
    clients: dict[str, GitClient] = {}
    for name, cfg in providers.items():
        ptype = cfg.get("type", "").lower()
        cls = registry.get(ptype)
        if cls is None:
            raise ValueError(
                f"Unknown provider type '{ptype}' for GIT_PROVIDER__{name.upper()}. "
                f"Supported: {', '.join(registry)}"
            )
        clients[name] = cls(
            provider_name=name,
            token=cfg["token"],
            base_url=cfg.get("url", ""),
            user=cfg.get("user", ""),
        )
    return clients


def init_clients() -> None:
    """Initialize global client registry (called from server lifespan)."""
    global _clients, _default_provider
    _clients = build_clients()
    if _clients:
        _default_provider = next(iter(_clients))


async def close_clients() -> None:
    """Close all clients."""
    for client in _clients.values():
        await client.close()
    _clients.clear()


def get_client(provider: str = "") -> GitClient:
    """Get a client by provider name. Empty = default (first configured)."""
    if not _clients:
        raise RuntimeError("No git providers configured. Set GIT_PROVIDER__*__* env vars.")
    name = provider.lower() if provider else _default_provider
    if name not in _clients:
        available = ", ".join(_clients)
        raise ValueError(f"Provider '{name}' not found. Available: {available}")
    return _clients[name]


def list_provider_names() -> list[str]:
    """Return list of configured provider names."""
    return list(_clients)
