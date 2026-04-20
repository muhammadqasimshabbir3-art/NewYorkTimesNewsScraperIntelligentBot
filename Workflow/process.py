"""
Process class that orchestrates the workflow execution.
"""
from pathlib import Path

from libraries.config import OUTPUT_DIR
from libraries.logging_file import logger
from Workflow.workflow import NewYorkTimesWorkflow


class Process:
    """Main process class that orchestrates the automation workflow."""

    def __init__(self):
        """Initialize the process."""
        logger.info("Initializing Process class.")
        self.workflow = NewYorkTimesWorkflow()
        self.execution_results = None

    def start(self) -> dict:
        """
        Start the automation process.

        Returns:
            dict: Execution results including saved file paths
        """
        logger.info("Starting automation process.")
        try:
            self.execution_results = self.workflow.execute()
            logger.info("Process completed successfully.")
            return self.execution_results
        except Exception as e:
            logger.error(f"Process failed with error: {e}")
            raise

    def get_output_directory(self) -> Path:
        """
        Get the output directory path.

        Returns:
            Path: Output directory path
        """
        return OUTPUT_DIR

    def get_saved_files(self) -> list[str]:
        """
        Get list of saved file paths.

        Returns:
            List[str]: List of saved file paths
        """
        if self.execution_results:
            saved = self.execution_results.get("saved_files")
            if isinstance(saved, list):
                return [str(f) for f in saved]
        return []
