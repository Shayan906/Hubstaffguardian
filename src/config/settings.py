"""
Settings management module.
Handles application configuration, credentials storage, and settings persistence.
"""

import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from cryptography.fernet import Fernet, InvalidToken
import base64
import hashlib

from .constants import SETTINGS_PATH, CREDENTIAL_TARGET, CONFIG_DIR

logger = logging.getLogger(__name__)


class SettingsManager:
    """
    Manages application settings with encryption support.
    Stores settings as JSON with encrypted sensitive values.
    """

    def __init__(self):
        """Initialize settings manager."""
        self.settings_path = SETTINGS_PATH
        self._encryption_key = self._generate_key()
        self._cipher = Fernet(self._encryption_key)
        self._settings: Dict[str, Any] = {}
        self._load_settings()

    @staticmethod
    def _generate_key() -> bytes:
        """Generate or retrieve encryption key."""
        key_path = CONFIG_DIR / ".key"
        
        if key_path.exists():
            with open(key_path, 'rb') as f:
                return f.read()
        
        # Generate new key based on machine
        try:
            import uuid
            machine_id = str(uuid.getnode())
        except Exception:
            machine_id = "default"
        
        # Create deterministic key based on machine ID
        key_hash = hashlib.sha256(machine_id.encode()).digest()
        key = base64.urlsafe_b64encode(key_hash)
        
        try:
            with open(key_path, 'wb') as f:
                f.write(key)
            # Secure the key file
            import stat
            import os
            os.chmod(str(key_path), stat.S_IRUSR | stat.S_IWUSR)
        except Exception as e:
            logger.warning(f"Could not save encryption key: {e}")
        
        return key

    def _load_settings(self) -> None:
        """Load settings from file."""
        if self.settings_path.exists():
            try:
                with open(self.settings_path, 'r') as f:
                    self._settings = json.load(f)
                logger.debug("Settings loaded from file")
            except Exception as e:
                logger.error(f"Failed to load settings: {e}")
                self._settings = {}
        else:
            self._settings = {}

    def _save_settings(self) -> None:
        """Save settings to file."""
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.settings_path, 'w') as f:
                json.dump(self._settings, f, indent=2)
            logger.debug("Settings saved to file")
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")

    def set(self, key: str, value: Any, encrypt: bool = False) -> None:
        """
        Set a setting value.
        
        Args:
            key: Setting key
            value: Setting value
            encrypt: Whether to encrypt the value
        """
        if encrypt and isinstance(value, str):
            try:
                encrypted = self._cipher.encrypt(value.encode())
                self._settings[key] = f"__encrypted__:{encrypted.decode()}"
            except Exception as e:
                logger.error(f"Failed to encrypt setting {key}: {e}")
                self._settings[key] = value
        else:
            self._settings[key] = value
        
        self._save_settings()

    def get(self, key: str, default: Any = None, decrypt: bool = False) -> Any:
        """
        Get a setting value.
        
        Args:
            key: Setting key
            default: Default value if key not found
            decrypt: Whether to decrypt the value
        
        Returns:
            Setting value or default
        """
        value = self._settings.get(key, default)
        
        if decrypt and isinstance(value, str) and value.startswith("__encrypted__:"):
            try:
                encrypted_part = value.replace("__encrypted__:", "")
                decrypted = self._cipher.decrypt(encrypted_part.encode())
                return decrypted.decode()
            except InvalidToken:
                logger.error(f"Failed to decrypt setting {key}")
                return default
            except Exception as e:
                logger.error(f"Error decrypting setting {key}: {e}")
                return default
        
        return value

    def delete(self, key: str) -> None:
        """Delete a setting."""
        if key in self._settings:
            del self._settings[key]
            self._save_settings()

    def get_all(self) -> Dict[str, Any]:
        """Get all settings (excluding encrypted values)."""
        return {k: v for k, v in self._settings.items() 
                if not (isinstance(v, str) and v.startswith("__encrypted__:"))}

    def clear(self) -> None:
        """Clear all settings."""
        self._settings = {}
        self._save_settings()


class WindowsCredentialManager:
    """
    Manages Hubstaff API tokens using Windows Credential Manager.
    Provides secure storage without requiring manual encryption.
    """

    @staticmethod
    def store_credential(token: str) -> bool:
        """
        Store API token in Windows Credential Manager.
        
        Args:
            token: API token to store
        
        Returns:
            True if successful, False otherwise
        """
        try:
            import ctypes
            from ctypes import wintypes
            
            # Windows API structures
            class CREDENTIAL(ctypes.Structure):
                pass
            
            CREDENTIAL_p = ctypes.POINTER(CREDENTIAL)
            
            # Load advapi32 dll
            advapi32 = ctypes.windll.advapi32
            kernel32 = ctypes.windll.kernel32
            
            # Define credential structure
            class CREDENTIAL_EX(ctypes.Structure):
                _fields_ = [
                    ("Flags", wintypes.DWORD),
                    ("Type", wintypes.DWORD),
                    ("TargetName", wintypes.LPWSTR),
                    ("Comment", wintypes.LPWSTR),
                    ("LastWritten", wintypes.FILETIME),
                    ("CredentialBlobSize", wintypes.DWORD),
                    ("CredentialBlob", ctypes.POINTER(wintypes.BYTE)),
                    ("Persist", wintypes.DWORD),
                    ("NumberOfAttributes", wintypes.DWORD),
                    ("Attributes", ctypes.c_void_p),
                    ("TargetAlias", wintypes.LPWSTR),
                    ("UserName", wintypes.LPWSTR),
                ]
            
            # Use pywin32 if available, otherwise use ctypes with winreg
            try:
                import keyring
                keyring.set_password(CREDENTIAL_TARGET, "token", token)
                logger.info("Token stored in system keyring")
                return True
            except ImportError:
                # Fallback to direct Windows API
                logger.warning("keyring module not available, using alternative storage")
                return False
        
        except Exception as e:
            logger.error(f"Failed to store credential in Windows Credential Manager: {e}")
            return False

    @staticmethod
    def retrieve_credential() -> Optional[str]:
        """
        Retrieve API token from Windows Credential Manager.
        
        Returns:
            API token if found, None otherwise
        """
        try:
            try:
                import keyring
                token = keyring.get_password(CREDENTIAL_TARGET, "token")
                if token:
                    logger.info("Token retrieved from system keyring")
                    return token
            except ImportError:
                logger.debug("keyring module not available")
                return None
        
        except Exception as e:
            logger.error(f"Failed to retrieve credential from Windows Credential Manager: {e}")
            return None

    @staticmethod
    def delete_credential() -> bool:
        """
        Delete API token from Windows Credential Manager.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            try:
                import keyring
                keyring.delete_password(CREDENTIAL_TARGET, "token")
                logger.info("Token deleted from system keyring")
                return True
            except keyring.errors.PasswordDeleteError:
                logger.warning("Token not found in system keyring")
                return False
            except ImportError:
                logger.debug("keyring module not available")
                return False
        
        except Exception as e:
            logger.error(f"Failed to delete credential from Windows Credential Manager: {e}")
            return False


# Global instances
settings = SettingsManager()
credential_manager = WindowsCredentialManager()


class AppSettings:
    """
    Application-level settings manager combining SettingsManager and credential management.
    Provides convenient access to common application settings.
    """

    @staticmethod
    def set_api_token(token: str) -> bool:
        """Store API token securely."""
        # Try Windows Credential Manager first
        if credential_manager.store_credential(token):
            return True
        
        # Fallback to encrypted settings
        settings.set('api_token', token, encrypt=True)
        return True

    @staticmethod
    def get_api_token() -> Optional[str]:
        """Retrieve API token from secure storage."""
        # Try Windows Credential Manager first
        token = credential_manager.retrieve_credential()
        if token:
            return token
        
        # Fallback to encrypted settings
        return settings.get('api_token', decrypt=True)

    @staticmethod
    def clear_api_token() -> None:
        """Clear stored API token."""
        credential_manager.delete_credential()
        settings.delete('api_token')

    @staticmethod
    def is_onboarded() -> bool:
        """Check if application is onboarded (token configured)."""
        return AppSettings.get_api_token() is not None

    @staticmethod
    def set_monitoring_enabled(enabled: bool) -> None:
        """Set monitoring enabled state."""
        settings.set('monitoring_enabled', enabled)

    @staticmethod
    def is_monitoring_enabled() -> bool:
        """Get monitoring enabled state."""
        return settings.get('monitoring_enabled', True)

    @staticmethod
    def set_user_id(user_id: int) -> None:
        """Store Hubstaff user ID."""
        settings.set('user_id', user_id)

    @staticmethod
    def get_user_id() -> Optional[int]:
        """Get Hubstaff user ID."""
        return settings.get('user_id')

    @staticmethod
    def set_user_name(name: str) -> None:
        """Store user name."""
        settings.set('user_name', name)

    @staticmethod
    def get_user_name() -> Optional[str]:
        """Get user name."""
        return settings.get('user_name')
