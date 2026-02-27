"""Pytest fixtures for WireMock-based integration tests."""

import os

import pytest

from hardmcp.config import ProviderConfig


@pytest.fixture(scope="session")
def github_base_url():
    """Base URL for the GitHub WireMock mock server."""
    return os.environ.get("GITHUB_MOCK_URL", "http://localhost:8081")


@pytest.fixture(scope="session")
def gitlab_base_url():
    """Base URL for the GitLab WireMock mock server."""
    return os.environ.get("GITLAB_MOCK_URL", "http://localhost:8082")


@pytest.fixture
def github_client(github_base_url):
    """GitHubClient pointed at the WireMock mock."""
    from mcp_git.providers.github import GitHubClient

    config = ProviderConfig(
        provider_type="github",
        token="test-token",
        base_url=github_base_url,
        extra={"user": "testuser"},
    )
    return GitHubClient(config)


@pytest.fixture
def gitlab_client(gitlab_base_url):
    """GitLabClient pointed at the WireMock mock."""
    from mcp_git.providers.gitlab import GitLabClient

    config = ProviderConfig(
        provider_type="gitlab",
        token="test-token",
        base_url=gitlab_base_url,
        extra={"user": "testuser"},
    )
    return GitLabClient(config)
