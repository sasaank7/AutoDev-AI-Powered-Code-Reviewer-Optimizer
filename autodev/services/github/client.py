"""
GitHub client for repository operations
"""

import logging
from typing import Dict, Any, Optional
import os

logger = logging.getLogger(__name__)


class GitHubClient:
    """
    GitHub API client
    """

    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub client

        Args:
            token: GitHub personal access token
        """
        self.token = token or os.getenv("GITHUB_TOKEN")

        if self.token:
            try:
                from github import Github
                self.client = Github(self.token)
                logger.info("Initialized GitHub client with token")
            except ImportError:
                raise ImportError("PyGithub not installed. Run: pip install PyGithub")
        else:
            logger.warning("No GitHub token provided. API rate limits will apply.")
            self.client = None

    def get_repo_info(self, repo_url: str) -> Dict[str, Any]:
        """
        Get basic information about a repository

        Args:
            repo_url: GitHub repository URL

        Returns:
            Repository information
        """
        # Extract owner and repo name from URL
        # Example: https://github.com/owner/repo
        parts = repo_url.rstrip('/').split('/')
        owner = parts[-2]
        repo_name = parts[-1]

        if self.client:
            try:
                repo = self.client.get_repo(f"{owner}/{repo_name}")
                return {
                    "name": repo.name,
                    "full_name": repo.full_name,
                    "description": repo.description,
                    "language": repo.language,
                    "stars": repo.stargazers_count,
                    "forks": repo.forks_count,
                    "default_branch": repo.default_branch
                }
            except Exception as e:
                logger.error(f"Error fetching repo info: {e}")
                raise
        else:
            # Basic info without API
            return {
                "owner": owner,
                "name": repo_name,
                "url": repo_url
            }


# Placeholder for future GitHub operations
