"""
Constants and configuration values for Hubstaff Guardian.
"""

import os
from pathlib import Path
from enum import Enum

# ============================================================================
# APPLICATION METADATA
# ============================================================================
APP_NAME = "Hubstaff Guardian"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Hubstaff Guardian Team"
APP_DESCRIPTION = "Enterprise-grade Hubstaff tracking monitor for Windows"

# ============================================================================
# PATHS AND DIRECTORIES
# ============================================================================
if os.getenv('APPDATA'):
    APP_DATA_DIR = Path(os.getenv('APPDATA')) / "HubstaffGuardian"
else:
    APP_DATA_DIR = Path.home() / "AppData" / "Roaming" / "HubstaffGuardian"

# Create directories if they don't exist
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_DIR = APP_DATA_DIR / "data"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

LOGS_DIR = APP_DATA_DIR / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

CONFIG_DIR = APP_DATA_DIR / "config"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "hubstaff_guardian.db"
SETTINGS_PATH = CONFIG_DIR / "settings.json"
LOG_FILE_PATH = LOGS_DIR / "hubstaff_guardian.log"

# ============================================================================
# TIME AND TIMEZONE
# ============================================================================
TIMEZONE = "Asia/Karachi"
MONITORING_START_HOUR = 12  # 12:00 PM PKT
MONITORING_END_HOUR = 20    # 8:00 PM PKT
MONITORING_DAYS = [0, 1, 2, 3, 4, 5]  # Sunday to Friday (0 = Sunday, 6 = Saturday)

# ============================================================================
# ALERT THRESHOLDS (in seconds)
# ============================================================================
ALERT_LEVEL_1_THRESHOLD = 2 * 60      # 2 minutes
ALERT_LEVEL_2_THRESHOLD = 5 * 60      # 5 minutes
ALERT_LEVEL_3_THRESHOLD = 10 * 60     # 10 minutes
ALERT_LEVEL_4_THRESHOLD = 15 * 60     # 15 minutes

# ============================================================================
# MONITORING AND CHECKING INTERVALS
# ============================================================================
MAIN_CHECK_INTERVAL = 30       # Main monitoring check interval (seconds)
VALIDATION_DELAY = 60          # Delay before re-checking when tracking appears stopped (seconds)
API_RETRY_INTERVAL = 10        # Retry API call interval (seconds)
MAX_API_RETRIES = 3            # Maximum API retry attempts
DAILY_REPORT_HOUR = 20         # Hour to generate daily reports (8 PM PKT)

# ============================================================================
# HUBSTAFF API CONFIGURATION
# ============================================================================
HUBSTAFF_API_BASE_URL = "https://api.hubstaff.com/v2"
HUBSTAFF_API_TIMEOUT = 10      # API request timeout (seconds)
HUBSTAFF_ENDPOINTS = {
    'me': '/me',
    'users': '/users',
    'activities': '/activities',
    'projects': '/projects',
    'tasks': '/tasks',
    'start_timer': '/timer/timer_activities/start',
    'stop_timer': '/timer/timer_activities/stop'
}

# ============================================================================
# TRACKING STATUS ENUM
# ============================================================================
class TrackingStatus(Enum):
    """Hubstaff tracking status states."""
    ACTIVE = "active"               # Tracking is running
    STOPPED = "stopped"             # Hubstaff is open but tracking stopped
    OFFLINE = "offline"             # Hubstaff is unavailable
    NO_INTERNET = "no_internet"     # No internet connection
    UNKNOWN = "unknown"             # Status cannot be determined

# ============================================================================
# ALERT LEVEL ENUM
# ============================================================================
class AlertLevel(Enum):
    """Alert escalation levels."""
    NONE = 0        # No alert
    LEVEL_1 = 1     # 2 minutes - Desktop notification
    LEVEL_2 = 2     # 5 minutes - Larger popup + warning sound
    LEVEL_3 = 3     # 10 minutes - Center-screen warning
    LEVEL_4 = 4     # 15+ minutes - Always-on-top flashing

# ============================================================================
# ALERT MESSAGES
# ============================================================================
ALERT_MESSAGES = {
    AlertLevel.LEVEL_1: "Hubstaff tracking appears inactive.",
    AlertLevel.LEVEL_2: "Reminder: Hubstaff tracking is still inactive.",
    AlertLevel.LEVEL_3: "10 minutes of work may be untracked. Please start Hubstaff immediately.",
    AlertLevel.LEVEL_4: "Critical: Significant work time may be missing from Hubstaff.",
    'recovered': "Hubstaff tracking restored successfully."
}

# ============================================================================
# WINDOWS CREDENTIAL MANAGER
# ============================================================================
CREDENTIAL_TARGET = "HubstaffGuardian:APIToken"

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 5

# ============================================================================
# UI CONFIGURATION
# ============================================================================
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
TRAY_ICON_SIZE = (32, 32)
REFRESH_INTERVAL = 1000  # UI refresh interval in milliseconds

# ============================================================================
# PERFORMANCE LIMITS
# ============================================================================
CPU_LIMIT_PERCENT = 5      # Maximum CPU usage percentage
MEMORY_LIMIT_MB = 150      # Maximum memory usage in MB
