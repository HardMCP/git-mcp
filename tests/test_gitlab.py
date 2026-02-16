"""Integration tests for GitLabClient against WireMock stubs.

Manual verification process (curl equivalents):

  # Authenticate and get current user
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/user

  # List groups
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/groups

  # List projects (owned)
  curl -H "PRIVATE-TOKEN: TOKEN" "https://gitlab.com/api/v4/projects?owned=True"

  # Get project by ID or URL-encoded path
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/2001
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/testuser%2Fhello-world

  # List branches
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/2001/repository/branches

  # Get repository tree
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/2001/repository/tree

  # Get file content (base64-encoded)
  curl -H "PRIVATE-TOKEN: TOKEN" "https://gitlab.com/api/v4/projects/2001/repository/files/README.md?ref=main"

  # List issues
  curl -H "PRIVATE-TOKEN: TOKEN" "https://gitlab.com/api/v4/projects/2001/issues?state=opened"

  # Get single issue
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/2001/issues/1

  # Create issue
  curl -X POST -H "PRIVATE-TOKEN: TOKEN" -d '{"title":"New issue"}' https://gitlab.com/api/v4/projects/2001/issues

  # List merge requests
  curl -H "PRIVATE-TOKEN: TOKEN" "https://gitlab.com/api/v4/projects/2001/merge_requests?state=opened"

  # Get merge request
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/2001/merge_requests/42

  # List pipelines
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/2001/pipelines

  # Get pipeline
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/2001/pipelines/6001

  # List pipeline jobs
  curl -H "PRIVATE-TOKEN: TOKEN" https://gitlab.com/api/v4/projects/2001/pipelines/6001/jobs

Our client automates these calls and maps responses to unified Pydantic models.
Note: GitLab uses "opened" for open state; our client normalizes to "open".
"""

import pytest

from mcp_git.models.repos import Repo, Branch, FileContent, TreeItem
from mcp_git.models.issues import Issue, IssueComment
from mcp_git.models.pull_requests import PullRequest, PRComment
from mcp_git.models.pipelines import Pipeline, PipelineJob
from mcp_git.models.users import User, Organization

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


# --- Users ---


async def test_get_authenticated_user(gitlab_client):
    """GET /api/v4/user — maps to User model."""
    user = await gitlab_client.get_authenticated_user()
    assert isinstance(user, User)
    assert user.id == 1001
    assert user.username == "testuser"
    assert user.name == "Test User"
    assert user.email == "testuser@example.com"


async def test_list_organizations(gitlab_client):
    """GET /api/v4/groups — maps to Organization models."""
    orgs = await gitlab_client.list_organizations()
    assert isinstance(orgs, list)
    assert len(orgs) == 1
    org = orgs[0]
    assert isinstance(org, Organization)
    assert org.id == 5001
    assert org.name == "test-group"
    assert org.description == "A test group for development"


# --- Repos (Projects) ---


async def test_list_repos(gitlab_client):
    """GET /api/v4/projects?owned=True — maps to Repo models."""
    repos = await gitlab_client.list_repos()
    assert isinstance(repos, list)
    assert len(repos) == 2
    repo = repos[0]
    assert isinstance(repo, Repo)
    assert repo.id == 2001
    assert repo.name == "hello-world"
    assert repo.full_name == "testuser/hello-world"
    assert repo.private is False  # visibility: public


async def test_get_repo(gitlab_client):
    """GET /api/v4/projects/{id} — single Repo model."""
    repo = await gitlab_client.get_repo("2001")
    assert isinstance(repo, Repo)
    assert repo.id == 2001
    assert repo.name == "hello-world"
    assert repo.description == "A sample project for testing"
    assert repo.default_branch == "main"


async def test_list_branches(gitlab_client):
    """GET /api/v4/projects/{id}/repository/branches — Branch models."""
    branches = await gitlab_client.list_branches("2001")
    assert isinstance(branches, list)
    assert len(branches) == 2
    main = branches[0]
    assert isinstance(main, Branch)
    assert main.name == "main"
    assert main.sha == "abc123def456789012345678901234567890abcd"
    assert main.protected is True


async def test_list_repo_tree(gitlab_client):
    """GET /api/v4/projects/{id}/repository/tree — TreeItem models."""
    items = await gitlab_client.list_repo_tree("2001")
    assert isinstance(items, list)
    assert len(items) == 2
    readme = items[0]
    assert isinstance(readme, TreeItem)
    assert readme.path == "README.md"
    assert readme.type == "blob"


async def test_get_file(gitlab_client):
    """GET /api/v4/projects/{id}/repository/files/{path}?ref=main — FileContent decoded."""
    fc = await gitlab_client.get_file("2001", "README.md", ref="main")
    assert isinstance(fc, FileContent)
    assert fc.name == "README.md"
    assert fc.path == "README.md"
    assert fc.size == 26
    assert "Hello World" in fc.content
    assert fc.encoding == "utf-8"  # client decodes base64 → utf-8


async def test_compare_branches(gitlab_client):
    """GET /api/v4/projects/{id}/repository/compare?from=x&to=y — diff summary."""
    result = await gitlab_client.compare_branches("2001", "main", "feature-branch")
    assert isinstance(result, str)
    assert "total_commits: 1" in result
    assert "total_diffs: 1" in result


# --- Issues ---


async def test_list_issues(gitlab_client):
    """GET /api/v4/projects/{id}/issues?state=opened — maps to Issue models, state normalized."""
    issues = await gitlab_client.list_issues("2001", state="open")
    assert isinstance(issues, list)
    assert len(issues) == 2
    issue = issues[0]
    assert isinstance(issue, Issue)
    assert issue.id == 3001
    assert issue.number == 1  # GitLab iid
    assert issue.title == "Fix login button alignment"
    assert issue.state == "open"  # normalized from "opened"
    assert "bug" in issue.labels
    assert issue.assignee == "testuser"


async def test_get_issue(gitlab_client):
    """GET /api/v4/projects/{id}/issues/{iid} — single Issue."""
    issue = await gitlab_client.get_issue("2001", 1)
    assert isinstance(issue, Issue)
    assert issue.id == 3001
    assert issue.number == 1
    assert issue.body == "The login button is misaligned on mobile devices."


async def test_create_issue(gitlab_client):
    """POST /api/v4/projects/{id}/issues — creates Issue."""
    issue = await gitlab_client.create_issue(
        "2001",
        title="New test issue",
        body="Created via WireMock stub",
    )
    assert isinstance(issue, Issue)
    assert issue.id == 3099
    assert issue.number == 99
    assert issue.state == "open"  # normalized from "opened"


async def test_update_issue(gitlab_client):
    """PUT /api/v4/projects/{id}/issues/{iid} — updates Issue."""
    issue = await gitlab_client.update_issue(
        "2001", 1, state="closed"
    )
    assert isinstance(issue, Issue)
    assert issue.id == 3001


async def test_list_issue_comments(gitlab_client):
    """GET /api/v4/projects/{id}/issues/{iid}/notes — IssueComment models."""
    comments = await gitlab_client.list_issue_comments("2001", 1)
    assert isinstance(comments, list)
    assert len(comments) == 1
    comment = comments[0]
    assert isinstance(comment, IssueComment)
    assert comment.id == 7001
    assert comment.body == "I can reproduce this on Chrome mobile."
    assert comment.author == "contributor1"


async def test_create_issue_comment(gitlab_client):
    """POST /api/v4/projects/{id}/issues/{iid}/notes — creates IssueComment."""
    comment = await gitlab_client.create_issue_comment("2001", 1, "New comment via stub")
    assert isinstance(comment, IssueComment)
    assert comment.id == 7099
    assert comment.body == "New comment via stub"


# --- Merge Requests ---


async def test_list_pull_requests(gitlab_client):
    """GET /api/v4/projects/{id}/merge_requests?state=opened — PullRequest models."""
    prs = await gitlab_client.list_pull_requests("2001", state="open")
    assert isinstance(prs, list)
    assert len(prs) == 1
    pr = prs[0]
    assert isinstance(pr, PullRequest)
    assert pr.id == 4001
    assert pr.number == 42  # GitLab iid
    assert pr.title == "Add user authentication"
    assert pr.state == "open"  # normalized from "opened"
    assert pr.source_branch == "feature-auth"
    assert pr.target_branch == "main"
    assert pr.author == "testuser"


async def test_get_pull_request(gitlab_client):
    """GET /api/v4/projects/{id}/merge_requests/{iid} — single PullRequest."""
    pr = await gitlab_client.get_pull_request("2001", 42)
    assert isinstance(pr, PullRequest)
    assert pr.id == 4001
    assert pr.number == 42
    assert pr.body == "Implements OAuth2 login flow."


async def test_create_pull_request(gitlab_client):
    """POST /api/v4/projects/{id}/merge_requests — creates PullRequest."""
    pr = await gitlab_client.create_pull_request(
        "2001",
        title="New MR via stub",
        source_branch="new-feature",
        target_branch="main",
        body="MR body",
    )
    assert isinstance(pr, PullRequest)
    assert pr.id == 4099
    assert pr.number == 99
    assert pr.state == "open"  # normalized from "opened"


async def test_list_pr_comments(gitlab_client):
    """GET /api/v4/projects/{id}/merge_requests/{iid}/notes — PRComment models."""
    comments = await gitlab_client.list_pr_comments("2001", 42)
    assert isinstance(comments, list)
    assert len(comments) == 1
    comment = comments[0]
    assert isinstance(comment, PRComment)
    assert comment.id == 8001
    assert comment.body == "Could you add more tests for the OAuth flow?"
    assert comment.author == "reviewer1"


async def test_create_pr_comment(gitlab_client):
    """POST /api/v4/projects/{id}/merge_requests/{iid}/notes — creates PRComment."""
    comment = await gitlab_client.create_pr_comment("2001", 42, "New MR comment via stub")
    assert isinstance(comment, PRComment)
    assert comment.id == 8099


# --- Pipelines ---


async def test_list_pipelines(gitlab_client):
    """GET /api/v4/projects/{id}/pipelines — Pipeline models."""
    pipelines = await gitlab_client.list_pipelines("2001")
    assert isinstance(pipelines, list)
    assert len(pipelines) == 1
    pl = pipelines[0]
    assert isinstance(pl, Pipeline)
    assert pl.id == 6001
    assert pl.status == "success"
    assert pl.ref == "main"
    assert pl.sha == "abc123def456789012345678901234567890abcd"


async def test_get_pipeline(gitlab_client):
    """GET /api/v4/projects/{id}/pipelines/{id} — single Pipeline."""
    pl = await gitlab_client.get_pipeline("2001", 6001)
    assert isinstance(pl, Pipeline)
    assert pl.id == 6001
    assert pl.status == "success"


async def test_list_pipeline_jobs(gitlab_client):
    """GET /api/v4/projects/{id}/pipelines/{id}/jobs — PipelineJob models."""
    jobs = await gitlab_client.list_pipeline_jobs("2001", 6001)
    assert isinstance(jobs, list)
    assert len(jobs) == 2
    build = jobs[0]
    assert isinstance(build, PipelineJob)
    assert build.id == 9001
    assert build.name == "build"
    assert build.stage == "build"
    assert build.status == "success"
    assert build.duration == 150.5
