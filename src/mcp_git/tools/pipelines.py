"""Pipeline / CI tools."""

from __future__ import annotations

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    """Register pipeline tools."""

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_pipelines(
        repo_path: str = "",
        ref: str = "",
        status: str = "",
        per_page: int = 30,
        page: int = 1,
    ) -> str:
        """List pipelines/workflow runs for a repository.

        Requires: GitHub -- Actions: Read | GitLab -- read_api scope

        Args:
            repo_path: Repository path.
            ref: Filter by branch or tag name.
            status: Filter by status.
            per_page: Results per page.
            page: Page number.
        """
        pipelines = await client.list_pipelines(repo_path, ref=ref, status=status, per_page=per_page, page=page)
        return "\n".join(str(p) for p in pipelines)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_pipeline(
        repo_path: str = "", pipeline_id: int = 0,
    ) -> str:
        """Get details of a specific pipeline/workflow run.

        Requires: GitHub -- Actions: Read | GitLab -- read_api scope

        Args:
            repo_path: Repository path.
            pipeline_id: Pipeline/run ID.
        """
        pipeline = await client.get_pipeline(repo_path, pipeline_id)
        return str(pipeline)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_pipeline_jobs(
        repo_path: str = "", pipeline_id: int = 0,
        per_page: int = 30, page: int = 1,
    ) -> str:
        """List jobs in a pipeline/workflow run.

        Requires: GitHub -- Actions: Read | GitLab -- read_api scope

        Args:
            repo_path: Repository path.
            pipeline_id: Pipeline/run ID.
            per_page: Results per page.
            page: Page number.
        """
        jobs = await client.list_pipeline_jobs(repo_path, pipeline_id, per_page=per_page, page=page)
        return "\n".join(str(j) for j in jobs)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_job_log(
        repo_path: str = "", job_id: int = 0,
    ) -> str:
        """Download log output for a specific CI job.

        Requires: GitHub -- Actions: Read | GitLab -- read_api scope

        Args:
            repo_path: Repository path.
            job_id: Job ID.

        Returns:
            Job log text (may be large).
        """
        return await client.get_job_log(repo_path, job_id)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def retry_pipeline(
        repo_path: str = "", pipeline_id: int = 0,
    ) -> str:
        """Retry a failed pipeline/workflow run.

        Requires: GitHub -- Actions: Write | GitLab -- api scope

        Args:
            repo_path: Repository path.
            pipeline_id: Pipeline/run ID to retry.
        """
        return await client.retry_pipeline(repo_path, pipeline_id)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def cancel_pipeline(
        repo_path: str = "", pipeline_id: int = 0,
    ) -> str:
        """Cancel a running pipeline. GitLab only.

        Requires: GitLab -- api scope

        Args:
            repo_path: Repository path.
            pipeline_id: Pipeline ID to cancel.
        """
        return await client.cancel_pipeline(repo_path, pipeline_id)

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def trigger_pipeline(
        repo_path: str = "",
        ref: str = "main",
        inputs: dict[str, str] | None = None,
    ) -> str:
        """Trigger a new pipeline/workflow run.

        Requires: GitHub -- Actions: Write | GitLab -- api scope

        Args:
            repo_path: Repository path.
            ref: Branch or tag name to run on.
            inputs: Optional input parameters/variables.
        """
        pipeline = await client.trigger_pipeline(repo_path, ref, inputs=inputs)
        return str(pipeline)
