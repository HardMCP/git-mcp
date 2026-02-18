"""Token authentication for MCP server."""

import os

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

MCP_TOKEN = os.environ.get("MCP_TOKEN", "")


def verify_token(token: str) -> bool:
    """Verify the provided token matches MCP_TOKEN."""
    if not MCP_TOKEN:
        return True  # Auth disabled if no token configured
    return token == MCP_TOKEN


class TokenAuthMiddleware(BaseHTTPMiddleware):
    """Bearer token authentication middleware for SSE/HTTP transport."""

    async def dispatch(self, request: Request, call_next):
        if MCP_TOKEN:
            auth = request.headers.get("Authorization", "")
            if not auth.startswith("Bearer ") or auth[7:] != MCP_TOKEN:
                return JSONResponse({"error": "Unauthorized"}, status_code=401)
        return await call_next(request)
