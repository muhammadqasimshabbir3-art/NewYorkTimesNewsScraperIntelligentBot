"""
Jira integration for issue tracking and project management.
"""
import os
from typing import Optional, Union

from jira import JIRA
from jira.resources import Issue

from libraries.logging_file import logger


class JiraManager:
    """Manage Jira operations."""

    def __init__(
        self,
        server: Optional[str] = None,
        username: Optional[str] = None,
        api_token: Optional[str] = None,
    ):
        self.server = server or os.getenv("JIRA_SERVER")
        self.username = username or os.getenv("JIRA_USERNAME")
        self.api_token = api_token or os.getenv("JIRA_API_TOKEN")
        self.jira: Optional[JIRA] = None

        if all([self.server, self.username, self.api_token]):
            self._connect()
        else:
            logger.warning("Jira credentials not fully configured. Some operations may fail.")

    def _connect(self) -> bool:
        """Connect to Jira."""
        if not all([self.server, self.username, self.api_token]):
            logger.error("Jira credentials not configured")
            return False

        try:
            self.jira = JIRA(server=self.server, basic_auth=(self.username, self.api_token))
            logger.info(f"Successfully connected to Jira: {self.server}")
            return True
        except Exception as e:
            logger.error(f"Error connecting to Jira: {str(e)}")
            return False

    def _ensure_jira(self) -> Optional[JIRA]:
        """Ensure Jira client exists (MyPy-safe)."""
        if not self.jira:
            if not self._connect():
                return None
        return self.jira

    def create_issue(
        self,
        project_key: str,
        summary: str,
        description: str,
        issue_type: str = "Task",
        assignee: Optional[str] = None,
        priority: Optional[str] = None,
        labels: Optional[list[str]] = None,
        custom_fields: Optional[dict] = None,
    ) -> Optional[str]:
        jira = self._ensure_jira()
        if jira is None:
            return None

        try:
            issue_dict: dict[str, Union[str, dict, list[str]]] = {
                "project": {"key": project_key},
                "summary": summary,
                "description": description,
                "issuetype": {"name": issue_type},
            }

            if assignee:
                issue_dict["assignee"] = {"name": assignee}
            if priority:
                issue_dict["priority"] = {"name": priority}
            if labels:
                issue_dict["labels"] = labels
            if custom_fields:
                issue_dict.update(custom_fields)

            new_issue: Issue = jira.create_issue(fields=issue_dict)
            logger.info(f"Successfully created Jira issue: {new_issue.key}")
            return str(new_issue.key)  # <-- cast to str
        except Exception as e:
            logger.error(f"Error creating Jira issue: {str(e)}")
            return None

    def get_issue(self, issue_key: str) -> Optional[dict]:
        jira = self._ensure_jira()
        if jira is None:
            return None

        try:
            issue: Issue = jira.issue(issue_key)
            return {
                "key": issue.key,
                "summary": issue.fields.summary,
                "description": issue.fields.description,
                "status": issue.fields.status.name,
                "assignee": issue.fields.assignee.name if issue.fields.assignee else None,
                "reporter": issue.fields.reporter.name if issue.fields.reporter else None,
                "created": issue.fields.created,
                "updated": issue.fields.updated,
                "priority": issue.fields.priority.name if issue.fields.priority else None,
                "labels": issue.fields.labels,
            }
        except Exception as e:
            logger.error(f"Error fetching issue {issue_key}: {str(e)}")
            return None

    def update_issue(
        self,
        issue_key: str,
        summary: Optional[str] = None,
        description: Optional[str] = None,
        assignee: Optional[str] = None,
        status: Optional[str] = None,
        labels: Optional[list[str]] = None,
    ) -> bool:
        jira = self._ensure_jira()
        if jira is None:
            return False

        try:
            update_dict: dict[str, Union[str, dict, list[str]]] = {}

            if summary:
                update_dict["summary"] = summary
            if description:
                update_dict["description"] = description
            if assignee:
                update_dict["assignee"] = {"name": assignee}
            if labels:
                update_dict["labels"] = labels

            issue: Issue = jira.issue(issue_key)
            issue.update(fields=update_dict)

            if status:
                jira.transition_issue(issue, status)

            logger.info(f"Successfully updated issue: {issue_key}")
            return True
        except Exception as e:
            logger.error(f"Error updating issue {issue_key}: {str(e)}")
            return False

    def add_comment(self, issue_key: str, comment: str) -> bool:
        jira = self._ensure_jira()
        if jira is None:
            return False

        try:
            issue: Issue = jira.issue(issue_key)
            jira.add_comment(issue, comment)
            logger.info(f"Successfully added comment to issue: {issue_key}")
            return True
        except Exception as e:
            logger.error(f"Error adding comment to issue {issue_key}: {str(e)}")
            return False

    def search_issues(self, jql: str, max_results: int = 50) -> list[dict]:
        jira = self._ensure_jira()
        if jira is None:
            return []

        try:
            issues = jira.search_issues(jql, maxResults=max_results)
            result: list[dict] = []

            for issue in issues:
                result.append(
                    {
                        "key": issue.key,
                        "summary": issue.fields.summary,
                        "status": issue.fields.status.name,
                        "assignee": issue.fields.assignee.name if issue.fields.assignee else None,
                    }
                )
            return result
        except Exception as e:
            logger.error(f"Error searching issues: {str(e)}")
            return []

    def create_subtask(
        self,
        parent_issue_key: str,
        summary: str,
        description: str,
        assignee: Optional[str] = None,
    ) -> Optional[str]:
        jira = self._ensure_jira()
        if jira is None:
            return None
        try:
            parent_issue: Issue = jira.issue(parent_issue_key)
            project_key = parent_issue.fields.project.key
            issue_dict: dict[str, Union[str, dict]] = {
                "project": {"key": project_key},
                "summary": summary,
                "description": description,
                "issuetype": {"name": "Sub-task"},
                "parent": {"key": parent_issue_key},
            }
            if assignee:
                issue_dict["assignee"] = {"name": assignee}

            new_issue: Issue = jira.create_issue(fields=issue_dict)
            logger.info(f"Successfully created subtask: {new_issue.key}")
            return str(new_issue.key)  # <-- cast to str
        except Exception as e:
            logger.error(f"Error creating subtask: {str(e)}")
            return None
