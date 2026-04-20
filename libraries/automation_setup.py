"""
Automation setup for Jira and Bitbucket integrations.
Handles initialization and error reporting.
"""
import os
from typing import Optional

from libraries.bitbucket_setup import BitbucketManager
from libraries.config import Config
from libraries.jira_setup import JiraManager
from libraries.logging_file import logger
from libraries.sharepoint import SharePointManager


class AutomationSetup:
    """Setup and manage automation integrations (Jira, Bitbucket, SharePoint)."""

    def __init__(self):
        """Initialize automation setup with integrations."""
        self.jira_manager: Optional[JiraManager] = None
        self.bitbucket_manager: Optional[BitbucketManager] = None
        self.sharepoint_manager: Optional[SharePointManager] = None
        self.jira_issue_key: Optional[str] = None

        self._initialize_jira()
        self._initialize_bitbucket()
        self._initialize_sharepoint()

    def _initialize_jira(self) -> None:
        """Initialize Jira manager if credentials are available."""
        try:
            server = os.getenv("JIRA_SERVER")
            username = os.getenv("JIRA_USERNAME")
            api_token = os.getenv("JIRA_API_TOKEN")

            if server and username and api_token:
                self.jira_manager = JiraManager(
                    server=server, username=username, api_token=api_token
                )
                logger.info("Jira manager initialized successfully")
            else:
                logger.warning("Jira credentials not fully configured, skipping Jira integration")
        except Exception as e:
            logger.error(f"Failed to initialize Jira manager: {e}")

    def _initialize_bitbucket(self) -> None:
        """Initialize Bitbucket manager if credentials are available."""
        try:
            workspace = os.getenv("BITBUCKET_WORKSPACE")
            username = os.getenv("BITBUCKET_USERNAME")
            app_password = os.getenv("BITBUCKET_APP_PASSWORD")

            if workspace and username and app_password:
                self.bitbucket_manager = BitbucketManager(
                    workspace=workspace, username=username, app_password=app_password
                )
                logger.info("Bitbucket manager initialized successfully")
            else:
                logger.warning(
                    "Bitbucket credentials not fully configured, skipping Bitbucket integration"
                )
        except Exception as e:
            logger.error(f"Failed to initialize Bitbucket manager: {e}")

    def _initialize_sharepoint(self) -> None:
        """Initialize SharePoint manager if credentials are available."""
        try:
            site_url = os.getenv("SHAREPOINT_SITE_URL")
            username = os.getenv("SHAREPOINT_USERNAME")
            password = os.getenv("SHAREPOINT_PASSWORD")

            if site_url and username and password:
                self.sharepoint_manager = SharePointManager(
                    site_url=site_url, username=username, password=password
                )
                logger.info("SharePoint manager initialized successfully")
            else:
                logger.warning(
                    "SharePoint credentials not fully configured, skipping SharePoint integration"
                )
        except Exception as e:
            logger.error(f"Failed to initialize SharePoint manager: {e}")

    def create_jira_issue(
        self, project_key: Optional[str] = None, summary: Optional[str] = None
    ) -> Optional[str]:
        """
        Create a Jira issue for tracking the automation run.

        Args:
            project_key: Jira project key (defaults to JIRA_PROJECT_KEY env var)
            summary: Issue summary (defaults to automation run summary)

        Returns:
            str: Issue key if created successfully, None otherwise
        """
        if not self.jira_manager:
            logger.warning("Jira manager not initialized, skipping issue creation")
            return None

        try:
            project_key = project_key or os.getenv("JIRA_PROJECT_KEY") or "AUTO"
            summary = summary or "New York Times Automation - Data Extraction Run"
            description = f"""
Automation run started for New York Times data extraction.
- Bot: New York Times Automation Data Extractor
- Environment: {'Robocorp' if os.getenv('RC_ENVIRONMENT') else 'Local'}
            """.strip()

            self.jira_issue_key = self.jira_manager.create_issue(
                project_key=project_key, summary=summary, description=description, issue_type="Task"
            )

            if self.jira_issue_key:
                logger.info(f"Created Jira issue: {self.jira_issue_key}")
            return self.jira_issue_key
        except Exception as e:
            logger.error(f"Failed to create Jira issue: {e}")
            return None

    def update_jira_issue_status(self, status: str, comment: Optional[str] = None) -> bool:
        """
        Update Jira issue status and add comment.

        Args:
            status: New status (e.g., "Done", "In Progress")
            comment: Optional comment to add

        Returns:
            bool: True if update successful, False otherwise
        """
        if not self.jira_manager or not self.jira_issue_key:
            return False

        try:
            if comment:
                self.jira_manager.add_comment(self.jira_issue_key, comment)
            return self.jira_manager.update_issue(issue_key=self.jira_issue_key, status=status)
        except Exception as e:
            logger.error(f"Failed to update Jira issue: {e}")
            return False

    def handle_error(self, error: Exception) -> None:
        """
        Handle errors by logging and updating Jira issue.

        Args:
            error: Exception that occurred
        """
        error_message = f"Error occurred: {str(error)}"
        logger.error(error_message)

        if self.jira_manager and self.jira_issue_key:
            try:
                self.jira_manager.add_comment(
                    self.jira_issue_key, f"Automation failed with error: {error_message}"
                )
                self.jira_manager.update_issue(issue_key=self.jira_issue_key, status="Failed")
            except Exception as e:
                logger.error(f"Failed to update Jira issue with error: {e}")

    def upload_to_sharepoint(self, file_path: str, remote_folder: Optional[str] = None) -> bool:
        """
        Upload file to SharePoint.

        Args:
            file_path: Path to file to upload
            remote_folder: Remote folder in SharePoint (defaults to SHAREPOINT_REPORT_FOLDER)

        Returns:
            bool: True if upload successful, False otherwise
        """
        if not self.sharepoint_manager:
            logger.warning("SharePoint manager not initialized, skipping upload")
            return False
        try:
            folder: str = remote_folder or Config.SHAREPOINT_REPORT_FOLDER
            return self.sharepoint_manager.upload_report(file_path, folder)
        except Exception as e:
            logger.error(f"Failed to upload to SharePoint: {e}")
            return False
