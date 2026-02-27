"""Git provider registry."""

from __future__ import annotations

from hardmcp.config import ProviderConfig
from mcp_git.client import GitClient

REGISTRY: dict[str, type[GitClient]] = {}

_client: GitClient | None = None


def _ensure_registry() -> dict[str, type[GitClient]]:
    if not REGISTRY:
        from mcp_git.providers.github import GitHubClient
        from mcp_git.providers.gitlab import GitLabClient
        from mcp_git.providers.bitbucket import BitbucketClient
        from mcp_git.providers.gitea import GiteaClient

        REGISTRY["github"] = GitHubClient
        REGISTRY["gitlab"] = GitLabClient
        REGISTRY["bitbucket"] = BitbucketClient
        REGISTRY["gitea"] = GiteaClient
    return REGISTRY


def create_client(config: ProviderConfig) -> GitClient:
    """Create a provider client from config."""
    registry = _ensure_registry()
    ptype = config.provider_type.lower()
    cls = registry.get(ptype)
    if cls is None:
        raise ValueError(
            f"Unknown git provider type '{ptype}'. Supported: {', '.join(registry)}"
        )
    global _client
    _client = cls(config)
    return _client


def get_client() -> GitClient:
    """Get the singleton client. Must call create_client() first."""
    if _client is None:
        raise RuntimeError("No git client initialized. Call create_client() first.")
    return _client
