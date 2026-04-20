import json
from unittest.mock import patch

import pytest

from libraries.bitwarden_credential import BitwardenCredentialManagement


@pytest.fixture
def bw():
    with patch.object(
        BitwardenCredentialManagement,
        "_authenticate_oauth",
        return_value=True,
        create=True,  # ✅ FIX
    ):
        yield BitwardenCredentialManagement()


def test_detect_robocorp_environment():
    bw = BitwardenCredentialManagement()
    assert isinstance(bw.is_robocorp, bool)


def test_get_from_environment(monkeypatch, bw):
    monkeypatch.setenv("TEST_USERNAME", "user")
    monkeypatch.setenv("TEST_PASSWORD", "pass")

    result = bw._get_from_environment("test")
    assert result == {"username": "user", "password": "pass"}


def test_get_from_environment_none(bw):
    assert bw._get_from_environment("missing") is None


@patch("subprocess.run")
def test_get_from_bitwarden_single_item(mock_run, bw):
    bw.bw_session = "fake-session"

    mock_run.return_value.stdout = json.dumps(
        [
            {
                "login": {"username": "admin", "password": "secret"},
                "fields": [{"name": "api_key", "value": "123"}],
            }
        ]
    )

    result = bw._get_from_bitwarden("test")
    assert result["username"] == "admin"
    assert result["password"] == "secret"
    assert result["api_key"] == "123"


@patch("subprocess.run")
def test_get_from_bitwarden_item_not_found(mock_run, bw):
    bw.bw_session = "fake-session"
    mock_run.return_value.stdout = "[]"

    assert bw._get_from_bitwarden("missing") is None


def test_get_credential_priority_order(bw):
    with patch.object(bw, "_get_from_environment", return_value=None), patch.object(
        bw, "_get_from_bitwarden", return_value=None
    ), patch("libraries.bitwarden_credential.Vault") as mock_vault:
        mock_vault.return_value.get_secret.return_value = {"vault": "yes"}

        result = bw.get_credential("item")

        assert result == {"vault": "yes"}


def test_get_bitwarden_credentials_list(bw):
    with patch.object(bw, "get_credential", return_value={"x": 1}):
        result = bw.get_bitwarden_credentials(["a", "b"])
        assert "a" in result
        assert "b" in result
