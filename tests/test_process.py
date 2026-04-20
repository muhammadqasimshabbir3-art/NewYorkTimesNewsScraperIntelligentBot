"""
Unit tests for Workflow.process module
"""
from unittest.mock import Mock, patch

import pytest

from Workflow.process import Process


class TestProcess:
    """Test cases for Process class."""

    @patch("Workflow.process.NewYorkTimesWorkflow")
    def test_process_initialization(self, mock_workflow_class):
        """Test process initialization."""
        mock_workflow = Mock()
        mock_workflow_class.return_value = mock_workflow

        process = Process()

        assert process.workflow == mock_workflow
        mock_workflow_class.assert_called_once()

    @patch("Workflow.process.NewYorkTimesWorkflow")
    def test_start_success(self, mock_workflow_class):
        """Test successful process start."""
        mock_workflow = Mock()
        mock_workflow_class.return_value = mock_workflow

        process = Process()
        process.start()

        mock_workflow.execute.assert_called_once()

    @patch("Workflow.process.NewYorkTimesWorkflow")
    def test_start_with_error(self, mock_workflow_class):
        """Test process start with error."""
        mock_workflow = Mock()
        mock_workflow.execute.side_effect = Exception("Test error")
        mock_workflow_class.return_value = mock_workflow

        process = Process()

        with pytest.raises(Exception, match="Test error"):
            process.start()
