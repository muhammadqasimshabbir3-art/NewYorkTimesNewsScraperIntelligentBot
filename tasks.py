"""
Entry point for running the New York Times automation workflow.
This file triggers the Process class and prints final results.
"""

from robocorp.tasks import task

from libraries.logging_file import logger
from Workflow.process import Process


@task
def run_bot():
    logger.info("===== Starting New York Times Automation Task =====")

    try:
        process = Process()
        results = process.start()
        logger.info("===== Automation Completed Successfully =====")
        logger.info(f"Total Articles Extracted: {results.get('articles_count')}")
        logger.info(f"Excel File Saved At: {results.get('excel_file')}")
        logger.info(f"Output Folder: {results.get('output_dir')}")
        saved_files = results.get("saved_files", [])
        if saved_files:
            logger.info("Saved Files List:")
            for f in saved_files:
                logger.info(f"- {f}")
    except Exception as error:
        logger.error(f"Task failed: {error}")
        print(f"Error occurred: {error}")


run_bot()
