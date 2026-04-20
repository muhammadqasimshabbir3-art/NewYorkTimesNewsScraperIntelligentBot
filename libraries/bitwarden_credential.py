"""
Bitwarden credential management for retrieving secrets.
Supports both local and Robocorp environments.
"""
import json
import os
import subprocess
from typing import Any, Optional, cast

from RPA.Robocorp.Vault import Vault

from libraries.logging_file import logger


class BitwardenCredentialManagement:
    """Manage credentials from Bitwarden."""

    def __init__(self):
        """Initialize Bitwarden credential management."""
        self.is_robocorp = self._detect_robocorp_environment()
        self.bw_session = None
        self.bw_access_token = None
        # Try to authenticate with Bitwarden if CLI is available (even in Robocorp)
        # This allows using Bitwarden credentials when CLI is available
        try:
            # Check if Bitwarden CLI is available
            result = subprocess.run(
                ["bw", "--version"], capture_output=True, check=False, timeout=2
            )
            if result.returncode == 0:
                # CLI is available, try to authenticate
                    self._unlock_bitwarden()
            else:
                # CLI check failed
                if not self.is_robocorp:
                    logger.warning(
                        "Bitwarden CLI not found. Will use Robocorp Vault or environment variables."
                    )
        except (
            FileNotFoundError,
            subprocess.TimeoutExpired,
            subprocess.CalledProcessError,
            OSError,
        ):
            # Bitwarden CLI not available, will use Robocorp Vault or environment variables
            if not self.is_robocorp:
                logger.warning(
                    "Bitwarden CLI not found. Will use Robocorp Vault or environment variables."
                )

    def _detect_robocorp_environment(self) -> bool:
        """
        Detect if running in Robocorp environment.

        Returns:
            bool: True if in Robocorp, False otherwise
        """
        return (
            os.getenv("RPA_SECRET_MANAGER") == "Robocorp.Vault.FileSecrets"
            or os.getenv("RC_ENVIRONMENT") is not None
            or os.path.exists("/tmp/robocorp-temp")
        )

    def _unlock_bitwarden(self) -> bool:
        """
        Unlock Bitwarden vault (local only).

        Returns:
            bool: True if unlocked successfully, False otherwise
        """
        try:
            # Check if already unlocked
            result = subprocess.run(["bw", "status"], capture_output=True, text=True, check=False)
            status = json.loads(result.stdout)
            if status.get("status") == "unlocked":
                self.bw_session = status.get("session")
                logger.info("Bitwarden already unlocked")
                return True

            # Try to unlock with environment variable, with hardcoded fallback
            bw_password = (
                os.getenv("BITWARDEN_PASSWORD") or os.getenv("BW_PASSWORD") or "F$abf7#2z8?EHMU"
            )
            if not bw_password:
                logger.warning("BITWARDEN_PASSWORD not set, trying to unlock interactively")
                return False

            result = subprocess.run(
                ["bw", "unlock", "--passwordenv", "BITWARDEN_PASSWORD", "--raw"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.bw_session = result.stdout.strip()
            logger.info("Bitwarden unlocked successfully")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to unlock Bitwarden: {e.stderr}")
            return False
        except FileNotFoundError:
            logger.warning(
                "Bitwarden CLI not found. Using Robocorp Vault or environment variables."
            )
            return False

    def get_secret(self, item_name: str) -> Optional[dict[Any, Any]]:
        try:
            from RPA.Robocorp.Vault import Vault

            vault = Vault()
            secret: Any = vault.get_secret(item_name)  # vault returns Any
            if secret is None:
                return None
            logger.info(f"Retrieved {item_name} from Robocorp Vault")
            return cast(dict[Any, Any], secret)  # ✅ MyPy-safe cast
        except ImportError:
            logger.warning("Robocorp Vault not installed or accessible")
            return None
        except Exception as e:
            logger.error(f"Error retrieving secret {item_name}: {str(e)}")
            return None

    def _get_from_bitwarden(self, item_name: str) -> Optional[dict]:
        """
        Get credential from Bitwarden (local).

        Args:
            item_name: Name of the credential item

        Returns:
            Dict: Credential dictionary or None
        """
        if not self.bw_session:
            logger.error("Bitwarden not unlocked")
            return None

        try:
            # Search for item
            result = subprocess.run(
                ["bw", "list", "items", "--search", item_name, "--session", self.bw_session],
                capture_output=True,
                text=True,
                check=True,
            )
            items = json.loads(result.stdout)
            if not items:
                logger.warning(f"Item '{item_name}' not found in Bitwarden")
                return None

            # Get the first matching item
            item = items[0]
            credential = {}

            # Extract login credentials
            if "login" in item:
                login = item["login"]
                credential["username"] = login.get("username", "")
                credential["password"] = login.get("password", "")

            # Extract custom fields
            if "fields" in item:
                for field in item["fields"]:
                    credential[field.get("name", "")] = field.get("value", "")

            logger.info(f"Retrieved {item_name} from Bitwarden")
            return credential
        except subprocess.CalledProcessError as e:
            logger.error(f"Error retrieving from Bitwarden: {e.stderr}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing Bitwarden response: {str(e)}")
            return None

    def _get_from_environment(self, item_name: str) -> Optional[dict]:
        """
        Get credential from environment variables (fallback).

        Args:
            item_name: Name of the credential item

        Returns:
            Dict: Credential dictionary or None
        """
        # Try common environment variable patterns
        username = os.getenv(f"{item_name.upper()}_USERNAME") or os.getenv(
            f"{item_name.upper()}_USER"
        )
        password = os.getenv(f"{item_name.upper()}_PASSWORD") or os.getenv(
            f"{item_name.upper()}_PASS"
        )
        if username and password:
            logger.info(f"Retrieved {item_name} from environment variables")
            return {"username": username, "password": password}
        return None

    def get_credential(self, item_name: str) -> Optional[dict]:
        """
        Get a single credential by name.

        Args:
            item_name: Name of the credential item

        Returns:
            Dict: Credential dictionary or None
        """
        # Try Robocorp Vault first
        try:
            vault = Vault()
            secret: Any = vault.get_secret(item_name)
            if secret is None:
                return None
            logger.info(f"Retrieved {item_name} from Robocorp Vault")
            return cast(dict, secret)
        except ImportError:
            logger.warning("Robocorp Vault not installed or accessible")
            return None
        except Exception as e:
            logger.error(f"Error retrieving secret {item_name}: {str(e)}")
            return None

    def get_bitwarden_credentials(self, items_list: list[str]) -> dict[str, dict]:
        """
        Get multiple credentials from Bitwarden/Robocorp Vault.

        Args:
            items_list: List of credential item names

        Returns:
            Dict: Dictionary of credentials keyed by item name
        """
        credentials = {}
        for item_name in items_list:
            credential = self.get_credential(item_name)
            if credential:
                credentials[item_name] = credential
            else:
                logger.warning(f"Failed to retrieve credential: {item_name}")
        return credentials
