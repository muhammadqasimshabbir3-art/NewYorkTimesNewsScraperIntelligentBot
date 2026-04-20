"""
Unit tests for libraries.bitbucket_setup module.
"""
import os
from unittest.mock import Mock, patch

from libraries.bitbucket_setup import BitbucketManager


class TestBitbucketManager:
    """Test cases for BitbucketManager class."""

    def test_init_with_parameters(self):
        """Test initialization with parameters."""
        manager = BitbucketManager(
            workspace="test-workspace", username="test-user", app_password="test-password"
        )
        assert manager.workspace == "test-workspace"
        assert manager.username == "test-user"
        assert manager.app_password == "test-password"
        assert manager.base_url == "https://api.bitbucket.org/2.0/workspaces/test-workspace"

    @patch.dict(
        os.environ,
        {
            "BITBUCKET_WORKSPACE": "env-workspace",
            "BITBUCKET_USERNAME": "env-user",
            "BITBUCKET_APP_PASSWORD": "env-password",
        },
    )
    def test_init_from_environment(self):
        """Test initialization from environment variables."""
        manager = BitbucketManager()
        assert manager.workspace == "env-workspace"
        assert manager.username == "env-user"
        assert manager.app_password == "env-password"

    def test_init_without_credentials(self):
        """Test initialization without credentials."""
        with patch.dict(os.environ, {}, clear=True):
            manager = BitbucketManager()
            assert (
                manager.workspace is None
                or manager.username is None
                or manager.app_password is None
            )

    def test_get_headers_with_credentials(self):
        """Test getting headers with credentials."""
        manager = BitbucketManager(
            workspace="test-workspace", username="test-user", app_password="test-password"
        )
        headers = manager._get_headers()
        assert "Authorization" in headers
        assert "Content-Type" in headers
        assert "Accept" in headers
        assert headers["Content-Type"] == "application/json"

    def test_get_headers_without_credentials(self):
        """Test getting headers without credentials."""
        with patch.dict(os.environ, {}, clear=True):
            manager = BitbucketManager()
            headers = manager._get_headers()
            assert headers == {}

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_repositories_success(self, mock_get):
        """Test getting repositories successfully."""
        mock_response = Mock()
        mock_response.json.return_value = {"values": [{"name": "repo1"}, {"name": "repo2"}]}
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        manager = BitbucketManager(
            workspace="test-workspace", username="test-user", app_password="test-password"
        )
        repos = manager.get_repositories()

        assert len(repos) == 2
        assert repos[0]["name"] == "repo1"
        mock_get.assert_called_once()

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_repositories_with_slug(self, mock_get):
        """Test getting specific repository by slug."""
        mock_response = Mock()
        mock_response.json.return_value = {"name": "test-repo"}
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        manager = BitbucketManager(
            workspace="test-workspace", username="test-user", app_password="test-password"
        )
        repos = manager.get_repositories("test-repo")

        assert len(repos) == 1
        assert repos[0]["name"] == "test-repo"

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_repositories_error(self, mock_get):
        """Test getting repositories with error."""
        from requests.exceptions import RequestException

        mock_get.side_effect = RequestException("Connection error")

        manager = BitbucketManager(
            workspace="test-workspace", username="test-user", app_password="test-password"
        )
        repos = manager.get_repositories()

        assert repos == []

    @patch("libraries.bitbucket_setup.requests.post")
    def test_trigger_pipeline_success(self, mock_post):
        """Test triggering pipeline successfully."""
        mock_response = Mock()
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        manager = BitbucketManager(
            workspace="test-workspace", username="test-user", app_password="test-password"
        )
        result = manager.trigger_pipeline("test-repo", "main")

        assert result is True
        mock_post.assert_called_once()

    @patch("libraries.bitbucket_setup.requests.post")
    def test_trigger_pipeline_with_variables(self, mock_post):
        """Test triggering pipeline with custom variables."""
        mock_response = Mock()
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        manager = BitbucketManager(
            workspace="test-workspace", username="test-user", app_password="test-password"
        )
        result = manager.trigger_pipeline("test-repo", "main", {"VAR1": "value1"})

        assert result is True
        call_args = mock_post.call_args
        assert "variables" in call_args[1]["json"]

    def test_get_workspace_info_without_workspace(self):
        """Test getting workspace info without workspace configured."""
        with patch.dict(os.environ, {}, clear=True):
            manager = BitbucketManager()
            result = manager.get_workspace_info()
            assert result is None
