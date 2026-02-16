"""Pipeline / CI tools."""

from __future__ import annotations

from fastmcp import FastMCP

from mcp_git.config import get_client


def register(mcp: FastMCP) -> None:
    """Register pipeline tools."""

    @mcp.tool()
    async def list_pipelines(
        provider: str = "",
        repo_path: str = "",
        ref: str = "",
        status: str = "",
        per_page: int = 30,
        page: int = 1,
    ) -> str:
        """List pipelines/workflow runs for a repository.

        Requires: GitHub — Actions: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            ref: Filter by branch or tag name.
            status: Filter by status.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        pipelines = await client.list_pipelines(repo_path, ref=ref, status=status, per_page=per_page, page=page)
        return "\n".join(p.to_text() for p in pipelines)

    @mcp.tool()
    async def get_pipeline(
        provider: str = "", repo_path: str = "", pipeline_id: int = 0,
    ) -> str:
        """Get details of a specific pipeline/workflow run.

        Requires: GitHub — Actions: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pipeline_id: Pipeline/run ID.
        """
        client = get_client(provider)
        pipeline = await client.get_pipeline(repo_path, pipeline_id)
        return pipeline.to_text()

    @mcp.tool()
    async def list_pipeline_jobs(
        provider: str = "", repo_path: str = "", pipeline_id: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List jobs in a pipeline/workflow run.

        Requires: GitHub — Actions: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pipeline_id: Pipeline/run ID.
            per_page: Results per page.
            page: Page number.
        """
        client = get_client(provider)
        jobs = await client.list_pipeline_jobs(repo_path, pipeline_id, per_page=per_page, page=page)
        return "\n".join(j.to_text() for j in jobs)

    @mcp.tool()
    async def get_job_log(
        provider: str = "", repo_path: str = "", job_id: int = 0,
    ) -> str:
        """Download log output for a specific CI job.

        Requires: GitHub — Actions: Read | GitLab — read_api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            job_id: Job ID.

        Returns:
            Job log text (may be large).
        """
        client = get_client(provider)
        return await client.get_job_log(repo_path, job_id)

    @mcp.tool()
    async def retry_pipeline(
        provider: str = "", repo_path: str = "", pipeline_id: int = 0,
    ) -> str:
        """Retry a failed pipeline/workflow run.

        Requires: GitHub — Actions: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pipeline_id: Pipeline/run ID to retry.
        """
        client = get_client(provider)
        return await client.retry_pipeline(repo_path, pipeline_id)

    @mcp.tool()
    async def cancel_pipeline(
        provider: str = "", repo_path: str = "", pipeline_id: int = 0,
    ) -> str:
        """Cancel a running pipeline. GitLab only.

        Requires: GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            pipeline_id: Pipeline ID to cancel.
        """
        client = get_client(provider)
        return await client.cancel_pipeline(repo_path, pipeline_id)

    @mcp.tool()
    async def trigger_pipeline(
        provider: str = "",
        repo_path: str = "",
        ref: str = "main",
        inputs: dict[str, str] | None = None,
    ) -> str:
        """Trigger a new pipeline/workflow run.

        Requires: GitHub — Actions: Write | GitLab — api scope

        Args:
            provider: Provider instance name (empty = default).
            repo_path: Repository path.
            ref: Branch or tag name to run on.
            inputs: Optional input parameters/variables.
        """
        client = get_client(provider)
        pipeline = await client.trigger_pipeline(repo_path, ref, inputs=inputs)
        return pipeline.to_text()
