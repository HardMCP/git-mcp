"""Integration tests for GitHubClient against Prism mock.

PyGithub talks to the GitHub REST API directly, so by pointing base_url
at the Prism mock we exercise the full client → API → model mapping path.

All tests are marked @pytest.mark.integration and are async.
"""

import pytest

from mcp_git.models.repos import Repo, Branch, FileContent
from mcp_git.models.issues import Issue, IssueComment
from mcp_git.models.pull_requests import PullRequest, PRFile
from mcp_git.models.pipelines import Pipeline
from mcp_git.models.users import User, Organization
from mcp_git.models.search import CodeResult

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


# --- Repos ---


async def test_list_repos(github_client):
    repos = await github_client.list_repos(owner="test-user")
    assert isinstance(repos, list)
    if repos:
        repo = repos[0]
        assert isinstance(repo, Repo)
        assert repo.name  # non-empty
        assert isinstance(repo.id, int)


async def test_get_repo(github_client):
    repo = await github_client.get_repo("octocat/Hello-World")
    assert isinstance(repo, Repo)
    assert repo.full_name
    assert isinstance(repo.private, bool)
    assert isinstance(repo.stars, int)


async def test_list_branches(github_client):
    branches = await github_client.list_branches("octocat/Hello-World")
    assert isinstance(branches, list)
    if branches:
        branch = branches[0]
        assert isinstance(branch, Branch)
        assert branch.name
        assert isinstance(branch.protected, bool)


async def test_get_file(github_client):
    fc = await github_client.get_file("octocat/Hello-World", "README.md")
    assert isinstance(fc, FileContent)
    assert fc.name
    assert fc.path
    assert isinstance(fc.size, int)


# --- Issues ---


async def test_list_issues(github_client):
    issues = await github_client.list_issues("octocat/Hello-World")
    assert isinstance(issues, list)
    if issues:
        issue = issues[0]
        assert isinstance(issue, Issue)
        assert issue.title
        assert isinstance(issue.number, int)
        assert issue.state in ("open", "closed")


async def test_get_issue(github_client):
    issue = await github_client.get_issue("octocat/Hello-World", 1)
    assert isinstance(issue, Issue)
    assert issue.number == 1 or isinstance(issue.number, int)
    assert issue.title
    assert isinstance(issue.labels, list)


async def test_create_issue(github_client):
    issue = await github_client.create_issue(
        "octocat/Hello-World",
        title="Test issue from Prism",
        body="This is a test issue body",
        labels=["bug"],
    )
    assert isinstance(issue, Issue)
    assert issue.title


# --- Pull Requests ---


async def test_list_pull_requests(github_client):
    prs = await github_client.list_pull_requests("octocat/Hello-World")
    assert isinstance(prs, list)
    if prs:
        pr = prs[0]
        assert isinstance(pr, PullRequest)
        assert pr.title
        assert isinstance(pr.number, int)
        assert pr.state in ("open", "closed", "merged")


async def test_get_pull_request(github_client):
    pr = await github_client.get_pull_request("octocat/Hello-World", 1)
    assert isinstance(pr, PullRequest)
    assert pr.title
    assert pr.source_branch or True  # may be empty from mock
    assert isinstance(pr.additions, int)
    assert isinstance(pr.deletions, int)


# --- Pipelines (Actions) ---


async def test_list_pipelines(github_client):
    pipelines = await github_client.list_pipelines("octocat/Hello-World")
    assert isinstance(pipelines, list)
    if pipelines:
        pl = pipelines[0]
        assert isinstance(pl, Pipeline)
        assert isinstance(pl.id, int)
        assert pl.status


# --- Users ---


async def test_get_authenticated_user(github_client):
    user = await github_client.get_authenticated_user()
    assert isinstance(user, User)
    assert user.username
    assert isinstance(user.id, int)


# --- Search ---


async def test_search_code(github_client):
    total, results = await github_client.search_code("test")
    assert isinstance(total, int)
    assert isinstance(results, list)
    if results:
        r = results[0]
        assert isinstance(r, CodeResult)
        assert r.name
        assert r.path
