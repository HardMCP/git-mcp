"""Pytest fixtures for Prism-based integration tests."""

import os

import pytest


@pytest.fixture(scope="session")
def github_base_url():
    """Base URL for the GitHub Prism mock server."""
    return os.environ.get("GITHUB_MOCK_URL", "http://localhost:4010")


@pytest.fixture(scope="session")
def gitlab_base_url():
    """Base URL for the GitLab Prism mock server."""
    return os.environ.get("GITLAB_MOCK_URL", "http://localhost:4011")


@pytest.fixture
def github_client(github_base_url):
    """GitHubClient pointed at the Prism mock.

    PyGithub accepts base_url for GitHub Enterprise; the Prism mock serves
    the same schema on that base.
    """
    from mcp_git.clients.github import GitHubClient

    return GitHubClient(
        provider_name="test-github",
        token="test-token",
        base_url=github_base_url,
        user="test-user",
    )


@pytest.fixture
def gitlab_client(gitlab_base_url):
    """GitLabClient pointed at the Prism mock."""
    from mcp_git.clients.gitlab import GitLabClient

    return GitLabClient(
        provider_name="test-gitlab",
        token="test-token",
        base_url=gitlab_base_url,
        user="test-user",
    )
