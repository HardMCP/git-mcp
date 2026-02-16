"""Integration tests for GitHubClient against WireMock stubs.

Manual verification process (curl equivalents):

  # Get authenticated user
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/user

  # List repos for a user
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/users/testuser/repos?type=all&sort=updated

  # Get a repo
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/repos/testuser/hello-world

  # List branches
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/repos/testuser/hello-world/branches

  # Get file contents (returns base64-encoded content)
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/repos/testuser/hello-world/contents/README.md

  # List issues
  curl -H "Authorization: Bearer TOKEN" "https://api.github.com/repos/testuser/hello-world/issues?state=open&sort=created&direction=desc"

  # Get single issue
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/repos/testuser/hello-world/issues/1

  # Create issue
  curl -X POST -H "Authorization: Bearer TOKEN" -d '{"title":"New issue"}' https://api.github.com/repos/testuser/hello-world/issues

  # List pull requests
  curl -H "Authorization: Bearer TOKEN" "https://api.github.com/repos/testuser/hello-world/pulls?state=open"

  # Get pull request
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/repos/testuser/hello-world/pulls/42

  # List PR files
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/repos/testuser/hello-world/pulls/42/files

  # List workflow runs (Actions)
  curl -H "Authorization: Bearer TOKEN" https://api.github.com/repos/testuser/hello-world/actions/runs

  # Search code
  curl -H "Authorization: Bearer TOKEN" "https://api.github.com/search/code?q=oauth"

Our client automates these calls and maps responses to unified Pydantic models.
"""

import pytest

from mcp_git.models.repos import Repo, Branch, FileContent, TreeItem
from mcp_git.models.issues import Issue, IssueComment
from mcp_git.models.pull_requests import PullRequest, PRFile, PRComment
from mcp_git.models.pipelines import Pipeline, PipelineJob
from mcp_git.models.users import User, Organization
from mcp_git.models.search import CodeResult

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


# --- Users ---


async def test_get_authenticated_user(github_client):
    """GET /user — maps to User model with login, name, email, bio."""
    user = await github_client.get_authenticated_user()
    assert isinstance(user, User)
    assert user.id == 1001
    assert user.username == "testuser"
    assert user.name == "Test User"
    assert user.email == "testuser@example.com"
    assert user.bio == "A test user for WireMock stubs"


async def test_list_organizations(github_client):
    """GET /users/{user}/orgs — maps to Organization models."""
    orgs = await github_client.list_organizations()
    assert isinstance(orgs, list)
    assert len(orgs) == 1
    org = orgs[0]
    assert isinstance(org, Organization)
    assert org.id == 5001
    assert org.name == "test-org"
    assert org.description == "A test organization"


# --- Repos ---


async def test_list_repos(github_client):
    """GET /users/{owner}/repos — maps to Repo models with name, description, language."""
    repos = await github_client.list_repos(owner="testuser")
    assert isinstance(repos, list)
    assert len(repos) == 2
    repo = repos[0]
    assert isinstance(repo, Repo)
    assert repo.id == 2001
    assert repo.name == "hello-world"
    assert repo.full_name == "testuser/hello-world"
    assert repo.private is False
    assert repo.language == "Python"
    assert repo.stars == 42
    assert repo.forks == 7


async def test_get_repo(github_client):
    """GET /repos/{owner}/{repo} — maps to single Repo model."""
    repo = await github_client.get_repo("testuser/hello-world")
    assert isinstance(repo, Repo)
    assert repo.id == 2001
    assert repo.full_name == "testuser/hello-world"
    assert repo.description == "A sample repository for testing"
    assert repo.default_branch == "main"


async def test_list_branches(github_client):
    """GET /repos/{owner}/{repo}/branches — maps to Branch models."""
    branches = await github_client.list_branches("testuser/hello-world")
    assert isinstance(branches, list)
    assert len(branches) == 2
    main = branches[0]
    assert isinstance(main, Branch)
    assert main.name == "main"
    assert main.sha == "abc123def456789012345678901234567890abcd"
    assert main.protected is True
    feature = branches[1]
    assert feature.name == "feature-branch"
    assert feature.protected is False


async def test_list_repo_tree(github_client):
    """GET /repos/{owner}/{repo}/contents/ — root directory listing maps to TreeItem models."""
    items = await github_client.list_repo_tree("testuser/hello-world")
    assert isinstance(items, list)
    assert len(items) == 2
    readme = items[0]
    assert isinstance(readme, TreeItem)
    assert readme.path == "README.md"
    assert readme.type == "file"
    src = items[1]
    assert src.path == "src"
    assert src.type == "dir"


async def test_get_file(github_client):
    """GET /repos/{owner}/{repo}/contents/{path} — file content decoded from base64."""
    fc = await github_client.get_file("testuser/hello-world", "README.md")
    assert isinstance(fc, FileContent)
    assert fc.name == "README.md"
    assert fc.path == "README.md"
    assert fc.size == 26
    assert fc.sha == "abc123def456789012345678901234567890abcd"
    # base64 decode of "IyBIZWxsbyBXb3JsZAoKQSB0ZXN0IHJlcG8u" = "# Hello World\n\nA test repo."
    assert "Hello World" in fc.content
    assert fc.encoding == "utf-8"  # client decodes base64 → utf-8


# --- Issues ---


async def test_list_issues(github_client):
    """GET /repos/{owner}/{repo}/issues?state=open — maps to Issue models."""
    issues = await github_client.list_issues("testuser/hello-world", state="open")
    assert isinstance(issues, list)
    assert len(issues) == 2
    issue = issues[0]
    assert isinstance(issue, Issue)
    assert issue.id == 3001
    assert issue.number == 1
    assert issue.title == "Fix login button alignment"
    assert issue.state == "open"
    assert "bug" in issue.labels
    assert issue.assignee == "testuser"


async def test_get_issue(github_client):
    """GET /repos/{owner}/{repo}/issues/{number} — single Issue with full details."""
    issue = await github_client.get_issue("testuser/hello-world", 1)
    assert isinstance(issue, Issue)
    assert issue.id == 3001
    assert issue.number == 1
    assert issue.title == "Fix login button alignment"
    assert issue.body == "The login button is misaligned on mobile devices."
    assert "bug" in issue.labels


async def test_create_issue(github_client):
    """POST /repos/{owner}/{repo}/issues — creates and returns new Issue."""
    issue = await github_client.create_issue(
        "testuser/hello-world",
        title="New test issue",
        body="Created via WireMock stub",
    )
    assert isinstance(issue, Issue)
    assert issue.id == 3099
    assert issue.number == 99
    assert issue.state == "open"


async def test_update_issue(github_client):
    """PATCH /repos/{owner}/{repo}/issues/{number} — updates and returns Issue."""
    issue = await github_client.update_issue(
        "testuser/hello-world", 1, title="Updated title", state="closed"
    )
    assert isinstance(issue, Issue)
    # After PATCH, the stub returns the updated issue
    # The client re-reads the issue object after edit, so fields come from GET stub
    assert issue.id == 3001


async def test_list_issue_comments(github_client):
    """GET /repos/{owner}/{repo}/issues/{number}/comments — maps to IssueComment models."""
    comments = await github_client.list_issue_comments("testuser/hello-world", 1)
    assert isinstance(comments, list)
    assert len(comments) == 1
    comment = comments[0]
    assert isinstance(comment, IssueComment)
    assert comment.id == 7001
    assert comment.body == "I can reproduce this on Chrome mobile."
    assert comment.author == "contributor1"


async def test_create_issue_comment(github_client):
    """POST /repos/{owner}/{repo}/issues/{number}/comments — creates IssueComment."""
    comment = await github_client.create_issue_comment(
        "testuser/hello-world", 1, "New comment via stub"
    )
    assert isinstance(comment, IssueComment)
    assert comment.id == 7099
    assert comment.body == "New comment via stub"


# --- Pull Requests ---


async def test_list_pull_requests(github_client):
    """GET /repos/{owner}/{repo}/pulls?state=open — maps to PullRequest models."""
    prs = await github_client.list_pull_requests("testuser/hello-world", state="open")
    assert isinstance(prs, list)
    assert len(prs) == 1
    pr = prs[0]
    assert isinstance(pr, PullRequest)
    assert pr.id == 4001
    assert pr.number == 42
    assert pr.title == "Add user authentication"
    assert pr.state == "open"
    assert pr.source_branch == "feature-auth"
    assert pr.target_branch == "main"
    assert pr.author == "testuser"
    assert pr.changed_files == 5
    assert pr.additions == 120
    assert pr.deletions == 30


async def test_get_pull_request(github_client):
    """GET /repos/{owner}/{repo}/pulls/{number} — single PullRequest with full details."""
    pr = await github_client.get_pull_request("testuser/hello-world", 42)
    assert isinstance(pr, PullRequest)
    assert pr.id == 4001
    assert pr.number == 42
    assert pr.title == "Add user authentication"
    assert pr.body == "Implements OAuth2 login flow."
    assert pr.source_branch == "feature-auth"
    assert pr.target_branch == "main"


async def test_create_pull_request(github_client):
    """POST /repos/{owner}/{repo}/pulls — creates and returns PullRequest."""
    pr = await github_client.create_pull_request(
        "testuser/hello-world",
        title="New PR via stub",
        source_branch="new-feature",
        target_branch="main",
        body="PR body",
    )
    assert isinstance(pr, PullRequest)
    assert pr.id == 4099
    assert pr.number == 99
    assert pr.state == "open"


async def test_list_pr_files(github_client):
    """GET /repos/{owner}/{repo}/pulls/{number}/files — maps to PRFile models."""
    files = await github_client.list_pr_files("testuser/hello-world", 42)
    assert isinstance(files, list)
    assert len(files) == 2
    f = files[0]
    assert isinstance(f, PRFile)
    assert f.filename == "src/auth.py"
    assert f.status == "added"
    assert f.additions == 80
    assert f.deletions == 0


async def test_list_pr_comments(github_client):
    """GET /repos/{owner}/{repo}/issues/{number}/comments — PR comments via issues API."""
    comments = await github_client.list_pr_comments("testuser/hello-world", 42)
    assert isinstance(comments, list)
    # PR comments use the issues comment endpoint — stub returns 1 comment
    assert len(comments) >= 1
    comment = comments[0]
    assert isinstance(comment, PRComment)


# --- Pipelines (Actions) ---


async def test_list_pipelines(github_client):
    """GET /repos/{owner}/{repo}/actions/runs — maps workflow runs to Pipeline models."""
    pipelines = await github_client.list_pipelines("testuser/hello-world")
    assert isinstance(pipelines, list)
    assert len(pipelines) == 1
    pl = pipelines[0]
    assert isinstance(pl, Pipeline)
    assert pl.id == 6001
    assert pl.name == "CI Pipeline"
    assert pl.status == "completed"
    assert pl.conclusion == "success"
    assert pl.ref == "main"


async def test_get_pipeline(github_client):
    """GET /repos/{owner}/{repo}/actions/runs/{id} — single Pipeline."""
    pl = await github_client.get_pipeline("testuser/hello-world", 6001)
    assert isinstance(pl, Pipeline)
    assert pl.id == 6001
    assert pl.name == "CI Pipeline"
    assert pl.conclusion == "success"


async def test_list_pipeline_jobs(github_client):
    """GET /repos/{owner}/{repo}/actions/runs/{id}/jobs — maps to PipelineJob models."""
    jobs = await github_client.list_pipeline_jobs("testuser/hello-world", 6001)
    assert isinstance(jobs, list)
    assert len(jobs) == 2
    build = jobs[0]
    assert isinstance(build, PipelineJob)
    assert build.id == 9001
    assert build.name == "build"
    assert build.status == "completed"
    assert build.conclusion == "success"


# --- Search ---


async def test_search_code(github_client):
    """GET /search/code?q={query} — maps to CodeResult models."""
    total, results = await github_client.search_code("oauth")
    assert isinstance(total, int)
    assert total == 1
    assert isinstance(results, list)
    assert len(results) == 1
    r = results[0]
    assert isinstance(r, CodeResult)
    assert r.name == "auth.py"
    assert r.path == "src/auth.py"
    assert r.repo_full_name == "testuser/hello-world"
