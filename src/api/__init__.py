"""
Hubstaff API client module.
Handles all API communication with Hubstaff servers.
"""

import requests
from typing import Optional, Dict, Any, List
from datetime import datetime
import time

from ..config.constants import (
    HUBSTAFF_API_BASE_URL, HUBSTAFF_API_TIMEOUT,
    HUBSTAFF_ENDPOINTS, TrackingStatus
)
from ..config.settings import AppSettings
from ..utils import setup_logging, sanitize_log_message

logger = setup_logging(__name__)


class HubstaffAPIError(Exception):
    """Base exception for Hubstaff API errors."""
    pass


class HubstaffAPIClient:
    """
    Client for Hubstaff API.
    Provides methods to interact with Hubstaff servers.
    """

    def __init__(self, token: Optional[str] = None):
        """
        Initialize API client.
        
        Args:
            token: Hubstaff Personal Access Token
        """
        self.token = token or AppSettings.get_api_token()
        self.base_url = HUBSTAFF_API_BASE_URL
        self.timeout = HUBSTAFF_API_TIMEOUT
        self._user_cache = None
        self._cache_timestamp = None

    def _get_headers(self) -> Dict[str, str]:
        """
        Get request headers with authorization.
        
        Returns:
            Headers dictionary
        """
        return {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

    def _log_response(self, method: str, endpoint: str, status: int, response_text: str = None) -> None:
        """
        Log API response safely without exposing sensitive data.
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            status: HTTP status code
            response_text: Response text (optional)
        """
        sanitized_text = sanitize_log_message(response_text or "")
        logger.debug(f"{method} {endpoint} - Status: {status}")
        if status >= 400:
            logger.warning(f"API Error: {method} {endpoint} - {status}: {sanitized_text}")

    def validate_token(self) -> bool:
        """
        Validate the API token by making a test request.
        
        Returns:
            True if token is valid, False otherwise
        """
        if not self.token:
            logger.error("No API token configured")
            return False
        
        try:
            response = requests.get(
                f"{self.base_url}{HUBSTAFF_ENDPOINTS['me']}",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            self._log_response('GET', HUBSTAFF_ENDPOINTS['me'], response.status_code)
            
            if response.status_code == 200:
                logger.info("API token validated successfully")
                return True
            elif response.status_code == 401:
                logger.error("API token is invalid or expired")
                return False
            else:
                logger.error(f"Unexpected response when validating token: {response.status_code}")
                return False
        
        except requests.exceptions.Timeout:
            logger.error("API request timeout while validating token")
            return False
        except requests.exceptions.ConnectionError:
            logger.error("Connection error while validating token")
            return False
        except Exception as e:
            logger.error(f"Error validating token: {e}")
            return False

    def get_me(self, force_refresh: bool = False) -> Optional[Dict[str, Any]]:
        """
        Get current user information.
        
        Args:
            force_refresh: Force refresh from API instead of using cache
        
        Returns:
            User information dictionary or None
        """
        # Use cache if available and not forcing refresh
        if self._user_cache and not force_refresh:
            cache_age = datetime.now().timestamp() - self._cache_timestamp
            if cache_age < 300:  # 5 minute cache
                return self._user_cache
        
        try:
            response = requests.get(
                f"{self.base_url}{HUBSTAFF_ENDPOINTS['me']}",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            self._log_response('GET', HUBSTAFF_ENDPOINTS['me'], response.status_code)
            
            if response.status_code == 200:
                data = response.json()
                self._user_cache = data
                self._cache_timestamp = datetime.now().timestamp()
                
                # Store user info in settings
                user_data = data.get('user', {})
                AppSettings.set_user_id(user_data.get('id'))
                AppSettings.set_user_name(user_data.get('name'))
                
                logger.debug(f"Retrieved user info: {user_data.get('name')}")
                return data
            
            elif response.status_code == 401:
                logger.error("Authentication failed - token may be expired")
                raise HubstaffAPIError("Invalid or expired token")
            
            else:
                logger.error(f"Failed to get user info: {response.status_code}")
                raise HubstaffAPIError(f"API returned {response.status_code}")
        
        except requests.exceptions.Timeout:
            logger.error("Timeout retrieving user info")
            raise HubstaffAPIError("Request timeout")
        except requests.exceptions.ConnectionError:
            logger.error("Connection error retrieving user info")
            raise HubstaffAPIError("Connection error")
        except Exception as e:
            logger.error(f"Error retrieving user info: {e}")
            raise HubstaffAPIError(str(e))

    def get_current_activity(self) -> Optional[Dict[str, Any]]:
        """
        Get current user activity/timer status.
        
        Returns:
            Current activity information or None
        """
        try:
            response = requests.get(
                f"{self.base_url}{HUBSTAFF_ENDPOINTS['activities']}",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            self._log_response('GET', HUBSTAFF_ENDPOINTS['activities'], response.status_code)
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                
                if activities:
                    current_activity = activities[0]  # Most recent activity
                    logger.debug(f"Retrieved current activity: {current_activity.get('app', 'Unknown')}")
                    return current_activity
                
                logger.debug("No current activity found")
                return None
            
            elif response.status_code == 401:
                raise HubstaffAPIError("Invalid or expired token")
            
            else:
                logger.warning(f"Failed to get activities: {response.status_code}")
                return None
        
        except requests.exceptions.Timeout:
            logger.error("Timeout retrieving activities")
            raise HubstaffAPIError("Request timeout")
        except requests.exceptions.ConnectionError:
            logger.error("Connection error retrieving activities")
            raise HubstaffAPIError("Connection error")
        except Exception as e:
            logger.error(f"Error retrieving activities: {e}")
            raise HubstaffAPIError(str(e))

    def get_timer_status(self) -> Optional[Dict[str, Any]]:
        """
        Get timer status (tracking active/inactive).
        
        Returns:
            Timer status information or None
        """
        try:
            # Try to get current activity which includes timer info
            response = requests.get(
                f"{self.base_url}/me",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            self._log_response('GET', '/me', response.status_code)
            
            if response.status_code == 200:
                data = response.json()
                user = data.get('user', {})
                
                timer_running = user.get('status_since_new_timer') is not None
                
                logger.debug(f"Timer status retrieved: running={timer_running}")
                
                return {
                    'running': timer_running,
                    'started_at': user.get('status_since_new_timer'),
                    'user_id': user.get('id'),
                    'status': 'active' if timer_running else 'inactive'
                }
            
            else:
                logger.warning(f"Failed to get timer status: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error retrieving timer status: {e}")
            raise HubstaffAPIError(str(e))

    def get_projects(self) -> Optional[List[Dict[str, Any]]]:
        """
        Get list of projects.
        
        Returns:
            List of projects or None
        """
        try:
            response = requests.get(
                f"{self.base_url}{HUBSTAFF_ENDPOINTS['projects']}",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            self._log_response('GET', HUBSTAFF_ENDPOINTS['projects'], response.status_code)
            
            if response.status_code == 200:
                data = response.json()
                projects = data.get('projects', [])
                logger.debug(f"Retrieved {len(projects)} projects")
                return projects
            
            else:
                logger.warning(f"Failed to get projects: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error retrieving projects: {e}")
            return None

    def get_tasks(self, project_id: int) -> Optional[List[Dict[str, Any]]]:
        """
        Get list of tasks for a project.
        
        Args:
            project_id: Project ID
        
        Returns:
            List of tasks or None
        """
        try:
            response = requests.get(
                f"{self.base_url}{HUBSTAFF_ENDPOINTS['tasks']}?project_id={project_id}",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            self._log_response('GET', f"{HUBSTAFF_ENDPOINTS['tasks']} (project={project_id})", response.status_code)
            
            if response.status_code == 200:
                data = response.json()
                tasks = data.get('tasks', [])
                logger.debug(f"Retrieved {len(tasks)} tasks for project {project_id}")
                return tasks
            
            else:
                logger.warning(f"Failed to get tasks: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error retrieving tasks: {e}")
            return None

    def get_tracking_status(self) -> TrackingStatus:
        """
        Determine current Hubstaff tracking status.
        
        Returns:
            Current tracking status
        """
        try:
            timer_status = self.get_timer_status()
            
            if timer_status is None:
                return TrackingStatus.UNKNOWN
            
            if timer_status.get('running'):
                return TrackingStatus.ACTIVE
            else:
                return TrackingStatus.STOPPED
        
        except HubstaffAPIError as e:
            if "Connection error" in str(e):
                return TrackingStatus.NO_INTERNET
            else:
                return TrackingStatus.OFFLINE
        except Exception as e:
            logger.error(f"Error determining tracking status: {e}")
            return TrackingStatus.UNKNOWN

    def retry_with_backoff(self, func, max_retries: int = 3, initial_delay: int = 1) -> Optional[Any]:
        """
        Retry an API call with exponential backoff.
        
        Args:
            func: Function to retry
            max_retries: Maximum number of retries
            initial_delay: Initial delay in seconds
        
        Returns:
            Result from function or None
        """
        delay = initial_delay
        
        for attempt in range(max_retries):
            try:
                return func()
            except HubstaffAPIError as e:
                if attempt < max_retries - 1:
                    logger.warning(f"Attempt {attempt + 1} failed, retrying in {delay}s: {e}")
                    time.sleep(delay)
                    delay *= 2  # Exponential backoff
                else:
                    logger.error(f"All {max_retries} attempts failed: {e}")
                    return None
        
        return None
