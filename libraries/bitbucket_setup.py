"""
Bitbucket API integration for repository management and deployment.
"""
import os
from base64 import b64encode
from typing import Any, Optional, cast

import requests

from libraries.logging_file import logger


class BitbucketManager:
    """Manage Bitbucket repository operations."""

    def __init__(
        self,
        workspace: Optional[str] = None,
        username: Optional[str] = None,
        app_password: Optional[str] = None,
    ):
        """
        Initialize Bitbucket manager.
        Gets credentials from environment variables if not provided.

        Args:
            workspace: Bitbucket workspace name (defaults to BITBUCKET_WORKSPACE env var)
            username: Bitbucket username (defaults to BITBUCKET_USERNAME env var)
            app_password: Bitbucket app password (defaults to BITBUCKET_APP_PASSWORD env var)
        """
        self.workspace: Optional[str] = workspace or os.getenv("BITBUCKET_WORKSPACE")
        self.username: Optional[str] = username or os.getenv("BITBUCKET_USERNAME")
        self.app_password: Optional[str] = app_password or os.getenv("BITBUCKET_APP_PASSWORD")

        if not all([self.workspace, self.username, self.app_password]):
            logger.warning("Bitbucket credentials not fully configured. Some operations may fail.")

        self.base_url: Optional[str] = (
            f"https://api.bitbucket.org/2.0/workspaces/{self.workspace}" if self.workspace else None
        )

        self.auth: Optional[tuple[str, str]] = (
            (self.username, self.app_password) if self.username and self.app_password else None
        )

    def _get_headers(self) -> dict[str, str]:
        """Get request headers with authentication."""
        if not self.username or not self.app_password:
            logger.error("Bitbucket credentials not configured")
            return {}

        credentials = f"{self.username}:{self.app_password}"
        encoded_credentials = b64encode(credentials.encode()).decode()
        return {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def get_repositories(self, repo_slug: Optional[str] = None) -> list[dict[str, Any]]:
        """
        Get repository information.

        Args:
            repo_slug: Optional repository slug to get specific repo

        Returns:
            List[Dict]: Repository information
        """
        if not self.base_url:
            logger.error("Bitbucket workspace not configured")
            return []

        try:
            if repo_slug:
                url = f"{self.base_url}/repositories/{repo_slug}"
                response = requests.get(url, headers=self._get_headers(), auth=self.auth)
                response.raise_for_status()
                json_data = response.json()
                return cast(list[dict[str, Any]], [json_data])
            else:
                url = f"{self.base_url}/repositories"
                response = requests.get(url, headers=self._get_headers(), auth=self.auth)
                response.raise_for_status()
                json_data = response.json()
                values = json_data.get("values", [])
                if not isinstance(values, list):
                    values = []
                return cast(list[dict[str, Any]], values)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching repositories: {str(e)}")
            return []

    def trigger_pipeline(
        self,
        repo_slug: str,
        branch: str = "main",
        custom_variables: Optional[dict[str, str]] = None,
    ) -> bool:
        """
        Trigger a Bitbucket pipeline.

        Args:
            repo_slug: Repository slug
            branch: Branch to trigger pipeline for
            custom_variables: Optional custom variables for the pipeline

        Returns:
            bool: True if pipeline triggered successfully, False otherwise
        """
        if not self.base_url:
            logger.error("Bitbucket workspace not configured")
            return False

        try:
            url = f"{self.base_url}/repositories/{repo_slug}/pipelines"
            data: dict[str, Any] = {
                "target": {"ref_type": "branch", "type": "pipeline_ref_target", "ref_name": branch}
            }
            if custom_variables:
                data["target"]["selector"] = {"type": "custom", "pattern": branch}
                data["variables"] = [{"key": k, "value": v} for k, v in custom_variables.items()]

            response = requests.post(url, headers=self._get_headers(), auth=self.auth, json=data)
            response.raise_for_status()
            logger.info(f"Successfully triggered pipeline for {repo_slug} on branch {branch}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Error triggering pipeline: {str(e)}")
            return False

    def get_pipeline_status(
        self, repo_slug: str, pipeline_uuid: Optional[str] = None
    ) -> Optional[dict[str, Any]]:
        """
        Get pipeline status.

        Args:
            repo_slug: Repository slug
            pipeline_uuid: Optional pipeline UUID to get specific pipeline

        Returns:
            Dict: Pipeline status information
        """
        if not self.base_url:
            logger.error("Bitbucket workspace not configured")
            return None

        try:
            url = (
                f"{self.base_url}/repositories/{repo_slug}/pipelines/{pipeline_uuid}"
                if pipeline_uuid
                else f"{self.base_url}/repositories/{repo_slug}/pipelines?page=1&pagelen=1"
            )
            response = requests.get(url, headers=self._get_headers(), auth=self.auth)
            response.raise_for_status()
            json_data = response.json()
            if isinstance(json_data, dict):
                return cast(dict[str, Any], json_data)
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching pipeline status: {str(e)}")
            return None

    def create_deployment(self, repo_slug: str, environment: str, version: str) -> bool:
        """
        Create a deployment in Bitbucket.

        Args:
            repo_slug: Repository slug
            environment: Deployment environment name
            version: Version/tag to deploy

        Returns:
            bool: True if deployment created successfully, False otherwise
        """
        if not self.base_url:
            logger.error("Bitbucket workspace not configured")
            return False

        try:
            url = f"{self.base_url}/repositories/{repo_slug}/deployments"
            data: dict[str, Any] = {
                "environment": {"type": "deployment_environment", "uuid": environment},
                "release": {"type": "release", "name": version},
                "state": {"type": "deployment_state", "name": "PENDING"},
            }

            response = requests.post(url, headers=self._get_headers(), auth=self.auth, json=data)
            response.raise_for_status()
            logger.info(f"Successfully created deployment for {repo_slug} to {environment}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating deployment: {str(e)}")
            return False

    def get_workspace_info(self) -> Optional[dict[str, Any]]:
        """
        Get workspace information.

        Returns:
            Dict: Workspace information
        """
        if not self.workspace:
            logger.error("Bitbucket workspace not configured")
            return None

        try:
            url = f"https://api.bitbucket.org/2.0/workspaces/{self.workspace}"
            response = requests.get(url, headers=self._get_headers(), auth=self.auth)
            response.raise_for_status()
            json_data = response.json()
            if isinstance(json_data, dict):
                return cast(dict[str, Any], json_data)
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching workspace info: {str(e)}")
            return None
