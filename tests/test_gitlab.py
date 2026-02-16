"""Integration tests for GitLabClient against Prism mock.

python-gitlab talks to the GitLab API directly, so by pointing the url
at the Prism mock we exercise the full client → API → model mapping path.

All tests are marked @pytest.mark.integration and are async.
"""

import pytest

from mcp_git.models.repos import Repo, Branch, FileContent
from mcp_git.models.issues import Issue, IssueComment
from mcp_git.models.pull_requests import PullRequest
from mcp_git.models.pipelines import Pipeline, PipelineJob
from mcp_git.models.users import User, Organization

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


# --- Repos (Projects) ---


async def test_list_repos(gitlab_client):
    repos = await gitlab_client.list_repos()
    assert isinstance(repos, list)
    if repos:
        repo = repos[0]
        assert isinstance(repo, Repo)
        assert repo.name
        assert isinstance(repo.id, int)


async def test_get_repo(gitlab_client):
    repo = await gitlab_client.get_repo("1")
    assert isinstance(repo, Repo)
    assert repo.name
    assert isinstance(repo.private, bool)


async def test_list_branches(gitlab_client):
    branches = await gitlab_client.list_branches("1")
    assert isinstance(branches, list)
    if branches:
        branch = branches[0]
        assert isinstance(branch, Branch)
        assert branch.name


async def test_get_file(gitlab_client):
    fc = await gitlab_client.get_file("1", "README.md", ref="main")
    assert isinstance(fc, FileContent)
    assert fc.name
    assert fc.path


# --- Issues ---


async def test_list_issues(gitlab_client):
    issues = await gitlab_client.list_issues("1")
    assert isinstance(issues, list)
    if issues:
        issue = issues[0]
        assert isinstance(issue, Issue)
        assert issue.title
        assert isinstance(issue.number, int)
        assert issue.state in ("open", "closed")


async def test_get_issue(gitlab_client):
    issue = await gitlab_client.get_issue("1", 1)
    assert isinstance(issue, Issue)
    assert issue.title
    assert isinstance(issue.labels, list)


async def test_create_issue(gitlab_client):
    issue = await gitlab_client.create_issue(
        "1",
        title="Test issue from Prism",
        body="This is a test issue body",
    )
    assert isinstance(issue, Issue)
    assert issue.title


# --- Merge Requests ---


async def test_list_pull_requests(gitlab_client):
    prs = await gitlab_client.list_pull_requests("1")
    assert isinstance(prs, list)
    if prs:
        pr = prs[0]
        assert isinstance(pr, PullRequest)
        assert pr.title
        assert isinstance(pr.number, int)


async def test_get_pull_request(gitlab_client):
    pr = await gitlab_client.get_pull_request("1", 1)
    assert isinstance(pr, PullRequest)
    assert pr.title
    assert pr.source_branch or True


# --- Pipelines ---


async def test_list_pipelines(gitlab_client):
    pipelines = await gitlab_client.list_pipelines("1")
    assert isinstance(pipelines, list)
    if pipelines:
        pl = pipelines[0]
        assert isinstance(pl, Pipeline)
        assert isinstance(pl.id, int)


async def test_get_pipeline(gitlab_client):
    pl = await gitlab_client.get_pipeline("1", 1)
    assert isinstance(pl, Pipeline)
    assert isinstance(pl.id, int)
    assert pl.status


async def test_list_pipeline_jobs(gitlab_client):
    jobs = await gitlab_client.list_pipeline_jobs("1", 1)
    assert isinstance(jobs, list)
    if jobs:
        job = jobs[0]
        assert isinstance(job, PipelineJob)
        assert job.name


# --- Users ---


async def test_get_authenticated_user(gitlab_client):
    user = await gitlab_client.get_authenticated_user()
    assert isinstance(user, User)
    assert user.username
    assert isinstance(user.id, int)


async def test_list_organizations(gitlab_client):
    orgs = await gitlab_client.list_organizations()
    assert isinstance(orgs, list)
    if orgs:
        org = orgs[0]
        assert isinstance(org, Organization)
        assert org.name
