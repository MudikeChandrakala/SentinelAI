"""
Health check endpoint.

Simple, dependency-free endpoint used by the frontend, load balancers, or
CI checks to confirm the API process is up and responding.
"""

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check() -> dict:
    """Return a static health payload confirming the service is running."""
    return {"status": "healthy", "project": "SentinelAI"}
