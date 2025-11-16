"""
GitHub integration endpoints
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Optional
import logging

from ...core.schemas import GitHubRepoRequest, JobStatus
from ....services.github.client import GitHubClient

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/analyze-repo", response_model=JobStatus)
async def analyze_github_repo(
    request: GitHubRepoRequest,
    background_tasks: BackgroundTasks
):
    """
    Analyze a GitHub repository

    This operation is always async due to the potentially large size of repositories
    """
    try:
        logger.info(f"Queuing GitHub repo analysis: {request.repo_url}")

        # Validate GitHub URL
        if not request.repo_url.startswith("https://github.com/"):
            raise HTTPException(
                status_code=400,
                detail="Invalid GitHub URL. Must start with https://github.com/"
            )

        # TODO: Implement GitHub repo analysis
        # This would involve:
        # 1. Clone the repository
        # 2. Index files
        # 3. Run analysis on each file
        # 4. Aggregate results

        raise HTTPException(
            status_code=501,
            detail="GitHub repository analysis is not yet implemented"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing GitHub repo: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/repo-info")
async def get_repo_info(repo_url: str):
    """Get basic information about a GitHub repository"""
    try:
        client = GitHubClient()
        info = client.get_repo_info(repo_url)
        return info
    except Exception as e:
        logger.error(f"Error fetching repo info: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
