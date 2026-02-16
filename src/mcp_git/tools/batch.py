"""Anthropic Batch API export tools for multi-provider."""

from __future__ import annotations

import json
import os
import uuid

from fastmcp import FastMCP

from mcp_git.config import get_client

DEFAULT_BATCH_MODEL = os.environ.get("MCP_BATCH_MODEL", "claude-sonnet-4-20250514")

CODE_REVIEW_SYSTEM = (
    "You are a senior code reviewer. Review the pull request changes below. "
    "Identify bugs, security issues, performance problems, and style concerns. "
    "Be specific and actionable. Rate severity: critical, warning, suggestion."
)

ISSUE_TRIAGE_SYSTEM = (
    "You are a project manager triaging issues. For each issue, provide: "
    "1) Category (bug, feature, docs, infra, question) "
    "2) Priority (P0-critical, P1-high, P2-medium, P3-low) "
    "3) Estimated effort (small, medium, large) "
    "4) Brief recommended next action."
)


def _batch_line(custom_id: str, system: str, user_content: str, model: str = DEFAULT_BATCH_MODEL) -> str:
    """Build a single JSONL line for the Anthropic Batch API."""
    return json.dumps({
        "custom_id": custom_id,
        "params": {
            "model": model,
            "max_tokens": 4096,
            "system": system,
            "messages": [{"role": "user", "content": user_content}],
        },
    })


def register(mcp: FastMCP) -> None:
    """Register batch export tools."""

    @mcp.tool()
    async def export_pr_review_batch(
        provider: str = "",
        repo_path: str = "",
        state: str = "open",
        model: str = DEFAULT_BATCH_MODEL,
    ) -> str:
        """Export open pull requests as Anthropic Batch API JSONL for code review.

        Requires: GitHub — Pull requests: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            state: PR state filter (default: open).
            model: Anthropic model to use for reviews.

        Returns:
            JSONL string ready for Anthropic Batch API submission.
        """
        client = get_client(provider)
        prs = await client.list_pull_requests(repo_path, state=state, per_page=100)
        lines: list[str] = []
        for pr in prs:
            diff_text = ""
            try:
                files = await client.list_pr_files(repo_path, pr.number, per_page=100)
                diff_text = "\n".join(str(f) for f in files)
            except NotImplementedError:
                try:
                    diff_text = await client.list_pr_changes(repo_path, pr.number)
                except NotImplementedError:
                    pass

            user_content = (
                f"Review this pull request and provide feedback on code quality, "
                f"potential bugs, and suggestions for improvement.\n\n"
                f"## PR Details\n{str(pr)}\n\n"
                f"## Changes\n{diff_text}"
            )
            custom_id = f"pr-review-{client.provider_name}-{pr.number}-{uuid.uuid4().hex[:8]}"
            lines.append(_batch_line(custom_id, CODE_REVIEW_SYSTEM, user_content, model))

        return "\n".join(lines)

    @mcp.tool()
    async def export_issue_triage_batch(
        provider: str = "",
        repo_path: str = "",
        state: str = "open",
        model: str = DEFAULT_BATCH_MODEL,
    ) -> str:
        """Export open issues as Anthropic Batch API JSONL for triage/categorization.

        Requires: GitHub — Issues: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            state: Issue state filter (default: open).
            model: Anthropic model to use for triage.

        Returns:
            JSONL string ready for Anthropic Batch API submission.
        """
        client = get_client(provider)
        issues = await client.list_issues(repo_path, state=state, per_page=100)
        lines: list[str] = []
        for issue in issues:
            custom_id = f"issue-triage-{client.provider_name}-{issue.number}-{uuid.uuid4().hex[:8]}"
            lines.append(_batch_line(custom_id, ISSUE_TRIAGE_SYSTEM, str(issue), model))

        return "\n".join(lines)
