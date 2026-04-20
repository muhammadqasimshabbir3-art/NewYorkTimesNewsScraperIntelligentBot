"""
SharePoint integration for file uploads and management.
"""
import os
from typing import Optional

from office365.runtime.auth.authentication_context import AuthenticationContext
from office365.sharepoint.client_context import ClientContext

from libraries.logging_file import logger


class SharePointManager:
    """Manage SharePoint file operations."""

    def __init__(self, site_url: str, username: str, password: str, relative_url: str = ""):
        """
        Initialize SharePoint manager.
        """
        self.site_url = site_url
        self.username = username
        self.password = password
        self.relative_url = relative_url
        self.ctx: Optional[ClientContext] = None  # MyPy-safe

    def authenticate(self) -> bool:
        """
        Authenticate with SharePoint.
        """
        try:
            ctx_auth = AuthenticationContext(self.site_url)
            if ctx_auth.acquire_token_for_user(self.username, self.password):
                self.ctx = ClientContext(self.site_url, ctx_auth)
                logger.info("Successfully authenticated with SharePoint")
                return True
            else:
                logger.error("Failed to authenticate with SharePoint")
                return False
        except Exception as e:
            logger.error(f"SharePoint authentication error: {str(e)}")
            return False

    def _ensure_ctx(self) -> Optional[ClientContext]:
        """
        Internal helper to ensure ctx is initialized.
        MyPy-safe wrapper for all ctx usages.
        """
        if not self.ctx:
            if not self.authenticate():
                return None
        return self.ctx

    def upload_file(
        self,
        local_file_path: str,
        remote_folder_path: str,
        remote_file_name: Optional[str] = None,
    ) -> bool:
        """
        Upload a file to SharePoint.
        """
        ctx = self._ensure_ctx()
        if ctx is None:
            return False

        try:
            if not os.path.exists(local_file_path):
                logger.error(f"Local file not found: {local_file_path}")
                return False

            if remote_file_name is None:
                remote_file_name = os.path.basename(local_file_path)

            with open(local_file_path, "rb") as file_content:
                target_folder = ctx.web.get_folder_by_server_relative_url(remote_folder_path)
                _ = target_folder.upload_file(remote_file_name, file_content).execute_query()

            logger.info(f"Successfully uploaded {remote_file_name} to SharePoint")
            return True

        except Exception as e:
            logger.error(f"Error uploading file to SharePoint: {str(e)}")
            return False

    def upload_report(self, report_file_path: str, report_folder: str = "Reports") -> bool:
        """
        Upload report file to SharePoint.
        """
        remote_path = f"{self.relative_url}/{report_folder}" if self.relative_url else report_folder
        return self.upload_file(report_file_path, remote_path)

    def create_folder(self, folder_path: str) -> bool:
        """
        Create a folder in SharePoint.
        """
        ctx = self._ensure_ctx()
        if ctx is None:
            return False

        try:
            parent_folder = ctx.web.get_folder_by_server_relative_url(os.path.dirname(folder_path))
            parent_folder.folders.add(os.path.basename(folder_path)).execute_query()

            logger.info(f"Successfully created folder: {folder_path}")
            return True

        except Exception as e:
            logger.error(f"Error creating folder in SharePoint: {str(e)}")
            return False

    def list_files(self, folder_path: str) -> list[dict]:
        """
        List files in a SharePoint folder.
        """
        ctx = self._ensure_ctx()
        if ctx is None:
            return []

        try:
            folder = ctx.web.get_folder_by_server_relative_url(folder_path)
            files = folder.files
            ctx.load(files)
            ctx.execute_query()

            file_list: list[dict] = []

            for file in files:
                props = file.properties
                file_list.append(
                    {
                        "name": props.get("Name", ""),
                        "size": props.get("Length", 0),
                        "modified": props.get("TimeLastModified", ""),
                    }
                )
            return file_list

        except Exception as e:
            logger.error(f"Error listing files in SharePoint: {str(e)}")
            return []
