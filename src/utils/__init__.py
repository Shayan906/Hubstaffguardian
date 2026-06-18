"""
Utilities module for Hubstaff Guardian.
Contains logging, helpers, and common utility functions.
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional
from datetime import datetime
import pytz

from ..config.constants import (
    LOG_FILE_PATH, LOG_LEVEL, LOG_FORMAT, 
    LOG_MAX_BYTES, LOG_BACKUP_COUNT, TIMEZONE
)


def setup_logging(name: str, level: str = LOG_LEVEL) -> logging.Logger:
    """
    Setup logging for a module.
    
    Args:
        name: Logger name (usually __name__)
        level: Logging level
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    if logger.handlers:
        return logger
    
    # Set log level
    logger.setLevel(level)
    
    # Create logs directory
    LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        LOG_FILE_PATH,
        maxBytes=LOG_MAX_BYTES,
        backupCount=LOG_BACKUP_COUNT
    )
    file_handler.setLevel(level)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    
    # Formatter
    formatter = logging.Formatter(LOG_FORMAT)
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


class LoggerMixin:
    """Mixin to provide logging to any class."""
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class."""
        return logging.getLogger(self.__class__.__module__ + '.' + self.__class__.__name__)


def get_pkt_time() -> datetime:
    """
    Get current time in Pakistan timezone.
    
    Returns:
        Current time in PKT
    """
    tz = pytz.timezone(TIMEZONE)
    return datetime.now(tz)


def is_time_in_range(current_time: datetime, start_hour: int, end_hour: int) -> bool:
    """
    Check if current time is within range.
    
    Args:
        current_time: Time to check
        start_hour: Start hour (0-23)
        end_hour: End hour (0-23)
    
    Returns:
        True if time is in range
    """
    current_hour = current_time.hour
    return start_hour <= current_hour < end_hour


def is_monitoring_day(current_time: datetime, monitoring_days: list) -> bool:
    """
    Check if current day is a monitoring day.
    
    Args:
        current_time: Time to check
        monitoring_days: List of days to monitor (0=Sunday, 6=Saturday)
    
    Returns:
        True if current day is a monitoring day
    """
    return current_time.weekday() in monitoring_days or (current_time.weekday() == 6 and 0 in monitoring_days)


def format_duration(seconds: int) -> str:
    """
    Format duration in seconds to human-readable string.
    
    Args:
        seconds: Duration in seconds
    
    Returns:
        Formatted string (e.g., "1h 30m 45s")
    """
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    
    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 or not parts:
        parts.append(f"{secs}s")
    
    return " ".join(parts)


def format_timestamp(dt: Optional[datetime]) -> str:
    """
    Format datetime to readable string.
    
    Args:
        dt: Datetime to format
    
    Returns:
        Formatted string (e.g., "2025-01-15 14:30:45")
    """
    if dt is None:
        return "Never"
    
    if isinstance(dt, datetime):
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    
    return str(dt)


def sanitize_log_message(message: str) -> str:
    """
    Sanitize log message to remove sensitive data.
    
    Args:
        message: Message to sanitize
    
    Returns:
        Sanitized message
    """
    # Remove tokens and keys
    import re
    
    # Remove Bearer tokens
    message = re.sub(r'Bearer\s+\S+', 'Bearer [REDACTED]', message)
    
    # Remove authorization headers
    message = re.sub(r'"Authorization":\s*"[^"]*"', '"Authorization": "[REDACTED]"', message)
    
    # Remove API tokens
    message = re.sub(r'"token":\s*"[^"]*"', '"token": "[REDACTED]"', message)
    
    return message


class PerformanceMonitor:
    """Monitor application performance metrics."""
    
    @staticmethod
    def get_memory_usage() -> float:
        """Get memory usage in MB."""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / (1024 * 1024)
        except Exception:
            return 0.0

    @staticmethod
    def get_cpu_usage() -> float:
        """Get CPU usage percentage."""
        try:
            import psutil
            return psutil.cpu_percent(interval=0.1)
        except Exception:
            return 0.0

    @staticmethod
    def check_performance_limits(max_memory_mb: float = 150, max_cpu_percent: float = 5) -> tuple[bool, str]:
        """
        Check if performance is within acceptable limits.
        
        Args:
            max_memory_mb: Maximum memory usage in MB
            max_cpu_percent: Maximum CPU usage percentage
        
        Returns:
            Tuple of (is_healthy, message)
        """
        memory = PerformanceMonitor.get_memory_usage()
        cpu = PerformanceMonitor.get_cpu_usage()
        
        if memory > max_memory_mb:
            return False, f"Memory usage ({memory:.1f}MB) exceeds limit ({max_memory_mb}MB)"
        
        if cpu > max_cpu_percent:
            return False, f"CPU usage ({cpu:.1f}%) exceeds limit ({max_cpu_percent}%)"
        
        return True, f"Memory: {memory:.1f}MB, CPU: {cpu:.1f}%"
