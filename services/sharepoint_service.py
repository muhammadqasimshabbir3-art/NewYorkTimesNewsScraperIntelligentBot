"""SharePoint service for uploading files using SharePointManager API methods."""
import os
from pathlib import Path
from typing import Optional

from libraries.config import Config
from libraries.logging_file import logger
from libraries.sharepoint import SharePointManager


class SharePointService:
    """Service for handling SharePoint file uploads using SharePointManager API."""

    sharepoint_manager: Optional[SharePointManager]

    def __init__(self, sharepoint_manager: Optional[SharePointManager] = None) -> None:
        """
        Initialize SharePoint service.

        Args:
            sharepoint_manager: Optional SharePointManager instance (creates new if not provided)
        """
        if sharepoint_manager:
            self.sharepoint_manager = sharepoint_manager
        else:
            # Initialize from environment variables
            site_url = os.getenv("SHAREPOINT_SITE_URL")
            username = os.getenv("SHAREPOINT_USERNAME")
            password = os.getenv("SHAREPOINT_PASSWORD")

            if all([site_url, username, password]):
                from typing import cast

                self.sharepoint_manager = SharePointManager(
                    site_url=cast(str, site_url),
                    username=cast(str, username),
                    password=cast(str, password),
                )
                logger.info("SharePointService initialized with SharePointManager")
            else:
                self.sharepoint_manager = None
                logger.warning(
                    "SharePoint credentials not configured, SharePointService will skip uploads"
                )

    def upload_output_files(
        self, output_dir: Path, remote_folder: Optional[str] = None
    ) -> dict[str, list[str]]:
        remote_folder = remote_folder or Config.SHAREPOINT_REPORT_FOLDER
        results: dict[str, list[str]] = {"success": [], "failed": [], "skipped": []}

        if not self.sharepoint_manager:
            logger.warning("SharePoint manager not initialized, skipping uploads")
            results["skipped"].append("SharePoint not configured")
            return results

        self._ensure_folders_exist(remote_folder)

        # Excel file
        excel_file = output_dir / "search_results.xlsx"
        if excel_file.exists():
            logger.info(f"Uploading Excel file to SharePoint: {excel_file.name}")
            if self.sharepoint_manager.upload_report(str(excel_file), remote_folder):
                results["success"].append(str(excel_file))
                logger.info(f"Successfully uploaded {excel_file.name}")
            else:
                results["failed"].append(str(excel_file))
                logger.error(f"Failed to upload {excel_file.name}")

        # Images
        images_dir = output_dir / "download_images"
        if images_dir.exists() and images_dir.is_dir():
            image_files = list(images_dir.glob("*.png"))
            if image_files:
                logger.info(f"Uploading {len(image_files)} image files to SharePoint")
                images_folder = f"{remote_folder}/images"
                self._ensure_folders_exist(images_folder)

                for image_file in image_files:
                    if self.sharepoint_manager.upload_file(
                        local_file_path=str(image_file),
                        remote_folder_path=images_folder,
                        remote_file_name=image_file.name,
                    ):
                        results["success"].append(str(image_file))
                        logger.debug(f"Successfully uploaded {image_file.name}")
                    else:
                        results["failed"].append(str(image_file))
                        logger.error(f"Failed to upload {image_file.name}")

        # Log file
        log_file = output_dir / "bot_task_log.log"
        if log_file.exists():
            logger.info(f"Uploading log file to SharePoint: {log_file.name}")
            logs_folder = f"{remote_folder}/logs"
            self._ensure_folders_exist(logs_folder)

            if self.sharepoint_manager.upload_file(
                local_file_path=str(log_file),
                remote_folder_path=logs_folder,
                remote_file_name=log_file.name,
            ):
                results["success"].append(str(log_file))
                logger.info(f"Successfully uploaded {log_file.name}")
            else:
                results["failed"].append(str(log_file))
                logger.error(f"Failed to upload {log_file.name}")

        logger.info(
            f"SharePoint upload completed: {len(results['success'])} successful, {len(results['failed'])} failed"
        )
        return results

    def _ensure_folders_exist(self, folder_path: str) -> None:
        if not self.sharepoint_manager:
            return

        try:
            logger.debug(f"Folder {folder_path} exists in SharePoint")
        except Exception:
            logger.info(f"Creating folder in SharePoint: {folder_path}")
            try:
                self.sharepoint_manager.create_folder(folder_path)
            except Exception as e:
                logger.warning(
                    f"Could not create folder {folder_path}: {e}. Will attempt upload anyway."
                )

    def upload_file(
        self,
        file_path: Path,
        remote_folder: Optional[str] = None,
        remote_file_name: Optional[str] = None,
    ) -> bool:
        if not self.sharepoint_manager:
            logger.warning("SharePoint manager not initialized, skipping upload")
            return False

        remote_folder = remote_folder or Config.SHAREPOINT_REPORT_FOLDER
        return self.sharepoint_manager.upload_file(
            local_file_path=str(file_path),
            remote_folder_path=remote_folder,
            remote_file_name=remote_file_name or file_path.name,
        )

    def upload_report(self, file_path: Path, report_folder: Optional[str] = None) -> bool:
        if not self.sharepoint_manager:
            logger.warning("SharePoint manager not initialized, skipping upload")
            return False

        report_folder = report_folder or Config.SHAREPOINT_REPORT_FOLDER
        return self.sharepoint_manager.upload_report(str(file_path), report_folder)

    def list_files(self, folder_path: str) -> list[dict]:
        if not self.sharepoint_manager:
            logger.warning("SharePoint manager not initialized")
            return []

        return self.sharepoint_manager.list_files(folder_path)

    def create_folder(self, folder_path: str) -> bool:
        if not self.sharepoint_manager:
            logger.warning("SharePoint manager not initialized")
            return False

        return self.sharepoint_manager.create_folder(folder_path)
