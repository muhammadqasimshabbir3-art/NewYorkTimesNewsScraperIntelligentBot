"""Basic logging, centralized so sinks/other logging necessities can be customized centrally."""

import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
logger.propagate = False

formatter = logging.Formatter(
    r"%(asctime)s - %(levelname)-7s %(threadName)-12s [%(filename)s:%(lineno)s - %(funcName)s()] - %(message)s"
)
handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger.addHandler(handler)

# Add file handler if log path is configured
log_file_path = os.getenv("LOG_FILE_PATH", "output/bot_task_log.log")
log_dir = Path(log_file_path).parent
log_dir.mkdir(parents=True, exist_ok=True)
file_handler = logging.FileHandler(log_file_path)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def log_build_info() -> None:
    """Logs build information."""
    if os.path.exists("commit_info.json"):
        with open("commit_info.json") as json_file:
            commit_info = json.load(json_file)

        repository_name = commit_info["repository_name"]
        branch_name = commit_info["branch"]
        commit_message = commit_info["commit_message"]

        log_message = "\n------------------------ Build Info ------------------------\n"
        log_message += f"Repository: {repository_name}\n"
        log_message += f"Branch: {branch_name}\n"
        log_message += f'Last Commit: "{commit_message}"\n'
        log_message += f"Committed by {commit_info['author_display_name']} at {commit_info['commit_datetime']}\n"
        log_message += "------------------------------------------------------------"
        logger.info(log_message)


if __name__ == "__main__":
    logger.info("Info logging test")
    logger.warning("Warning logging test")
    logger.error("Error logging test")
    logger.exception(Exception("Exception logging test"))
