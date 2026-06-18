"""
Database module for Hubstaff Guardian.
Manages SQLite database operations and schema.
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Tuple, Dict, Any
import threading

from ..config.constants import DATABASE_PATH, TrackingStatus, AlertLevel
from ..utils import setup_logging

logger = setup_logging(__name__)


class DatabaseConnection:
    """Manages database connections with thread safety."""
    
    _local = threading.local()
    _lock = threading.Lock()
    
    @staticmethod
    def get_connection() -> sqlite3.Connection:
        """
        Get thread-local database connection.
        
        Returns:
            SQLite connection
        """
        if not hasattr(DatabaseConnection._local, 'connection'):
            DatabaseConnection._local.connection = sqlite3.connect(
                str(DATABASE_PATH),
                check_same_thread=False
            )
            DatabaseConnection._local.connection.row_factory = sqlite3.Row
        
        return DatabaseConnection._local.connection
    
    @staticmethod
    def close_connection() -> None:
        """Close thread-local database connection."""
        if hasattr(DatabaseConnection._local, 'connection'):
            DatabaseConnection._local.connection.close()
            delattr(DatabaseConnection._local, 'connection')


class Database:
    """Main database interface for Hubstaff Guardian."""
    
    @staticmethod
    def initialize() -> None:
        """Initialize database schema."""
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            # Create tables
            cursor.executescript("""
                -- Settings table
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    value TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                -- Monitoring sessions
                CREATE TABLE IF NOT EXISTS monitoring_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_date DATE NOT NULL,
                    is_monitoring_active INTEGER DEFAULT 1,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    total_monitoring_minutes INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(session_date)
                );

                -- Tracking events
                CREATE TABLE IF NOT EXISTS tracking_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    event_type TEXT NOT NULL,
                    tracking_status TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    details TEXT,
                    FOREIGN KEY(session_id) REFERENCES monitoring_sessions(id)
                );

                -- Tracking gaps (periods when tracking was stopped)
                CREATE TABLE IF NOT EXISTS tracking_gaps (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    gap_start TIMESTAMP NOT NULL,
                    gap_end TIMESTAMP,
                    gap_duration_seconds INTEGER,
                    recovered INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(session_id) REFERENCES monitoring_sessions(id)
                );

                -- Alerts history
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    alert_level INTEGER NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    message TEXT,
                    resolved INTEGER DEFAULT 0,
                    resolved_at TIMESTAMP,
                    FOREIGN KEY(session_id) REFERENCES monitoring_sessions(id)
                );

                -- Daily statistics
                CREATE TABLE IF NOT EXISTS daily_statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    statistics_date DATE UNIQUE NOT NULL,
                    total_monitoring_minutes INTEGER DEFAULT 0,
                    total_tracked_minutes INTEGER DEFAULT 0,
                    total_gap_minutes INTEGER DEFAULT 0,
                    total_missed_minutes INTEGER DEFAULT 0,
                    alert_count INTEGER DEFAULT 0,
                    longest_gap_minutes INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                -- Recovery events
                CREATE TABLE IF NOT EXISTS recovery_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    gap_id INTEGER,
                    recovery_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    recovery_type TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(gap_id) REFERENCES tracking_gaps(id)
                );

                -- API status log
                CREATE TABLE IF NOT EXISTS api_status_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    status TEXT NOT NULL,
                    error_message TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                -- Create indexes for performance
                CREATE INDEX IF NOT EXISTS idx_monitoring_sessions_date ON monitoring_sessions(session_date);
                CREATE INDEX IF NOT EXISTS idx_tracking_events_session ON tracking_events(session_id);
                CREATE INDEX IF NOT EXISTS idx_tracking_events_timestamp ON tracking_events(timestamp);
                CREATE INDEX IF NOT EXISTS idx_tracking_gaps_session ON tracking_gaps(session_id);
                CREATE INDEX IF NOT EXISTS idx_alerts_session ON alerts(session_id);
                CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp);
                CREATE INDEX IF NOT EXISTS idx_daily_statistics_date ON daily_statistics(statistics_date);
            """)
            
            conn.commit()
            logger.info("Database initialized successfully")
        
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    @staticmethod
    def create_or_get_session(session_date: str) -> int:
        """
        Create or get monitoring session for a date.
        
        Args:
            session_date: Date string (YYYY-MM-DD)
        
        Returns:
            Session ID
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "SELECT id FROM monitoring_sessions WHERE session_date = ?",
                (session_date,)
            )
            result = cursor.fetchone()
            
            if result:
                return result[0]
            
            # Create new session
            cursor.execute(
                """INSERT INTO monitoring_sessions (session_date, start_time)
                   VALUES (?, CURRENT_TIMESTAMP)""",
                (session_date,)
            )
            conn.commit()
            return cursor.lastrowid
        
        except Exception as e:
            logger.error(f"Failed to create/get session: {e}")
            raise

    @staticmethod
    def log_tracking_event(session_id: int, event_type: str, status: str, details: str = None) -> None:
        """
        Log a tracking event.
        
        Args:
            session_id: Session ID
            event_type: Type of event (start, stop, error, etc.)
            status: Tracking status
            details: Additional details
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """INSERT INTO tracking_events (session_id, event_type, tracking_status, details)
                   VALUES (?, ?, ?, ?)""",
                (session_id, event_type, status, details)
            )
            conn.commit()
            logger.debug(f"Logged tracking event: {event_type} - {status}")
        
        except Exception as e:
            logger.error(f"Failed to log tracking event: {e}")

    @staticmethod
    def record_tracking_gap(session_id: int, gap_start: datetime) -> int:
        """
        Record the start of a tracking gap.
        
        Args:
            session_id: Session ID
            gap_start: Gap start time
        
        Returns:
            Gap ID
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """INSERT INTO tracking_gaps (session_id, gap_start)
                   VALUES (?, ?)""",
                (session_id, gap_start)
            )
            conn.commit()
            return cursor.lastrowid
        
        except Exception as e:
            logger.error(f"Failed to record tracking gap: {e}")
            raise

    @staticmethod
    def resolve_tracking_gap(gap_id: int, gap_end: datetime) -> None:
        """
        Mark a tracking gap as resolved.
        
        Args:
            gap_id: Gap ID
            gap_end: Gap end time
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            # Calculate gap duration
            cursor.execute("SELECT gap_start FROM tracking_gaps WHERE id = ?", (gap_id,))
            result = cursor.fetchone()
            
            if result:
                gap_start = datetime.fromisoformat(result[0])
                duration_seconds = int((gap_end - gap_start).total_seconds())
                
                cursor.execute(
                    """UPDATE tracking_gaps SET gap_end = ?, gap_duration_seconds = ?, recovered = 1
                       WHERE id = ?""",
                    (gap_end, duration_seconds, gap_id)
                )
                conn.commit()
                logger.debug(f"Resolved tracking gap {gap_id}: {duration_seconds}s")
        
        except Exception as e:
            logger.error(f"Failed to resolve tracking gap: {e}")

    @staticmethod
    def log_alert(session_id: int, alert_level: AlertLevel, message: str) -> int:
        """
        Log an alert.
        
        Args:
            session_id: Session ID
            alert_level: Alert level
            message: Alert message
        
        Returns:
            Alert ID
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """INSERT INTO alerts (session_id, alert_level, message)
                   VALUES (?, ?, ?)""",
                (session_id, alert_level.value, message)
            )
            conn.commit()
            return cursor.lastrowid
        
        except Exception as e:
            logger.error(f"Failed to log alert: {e}")
            raise

    @staticmethod
    def resolve_alert(alert_id: int) -> None:
        """
        Mark an alert as resolved.
        
        Args:
            alert_id: Alert ID
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """UPDATE alerts SET resolved = 1, resolved_at = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (alert_id,)
            )
            conn.commit()
        
        except Exception as e:
            logger.error(f"Failed to resolve alert: {e}")

    @staticmethod
    def get_daily_statistics(date: str) -> Optional[Dict[str, Any]]:
        """
        Get daily statistics for a date.
        
        Args:
            date: Date string (YYYY-MM-DD)
        
        Returns:
            Statistics dictionary or None
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "SELECT * FROM daily_statistics WHERE statistics_date = ?",
                (date,)
            )
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            
            return None
        
        except Exception as e:
            logger.error(f"Failed to get daily statistics: {e}")
            return None

    @staticmethod
    def update_or_create_daily_statistics(date: str, stats: Dict[str, Any]) -> None:
        """
        Update or create daily statistics.
        
        Args:
            date: Date string (YYYY-MM-DD)
            stats: Statistics dictionary
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            existing = Database.get_daily_statistics(date)
            
            if existing:
                # Update existing
                update_fields = ", ".join([f"{k} = ?" for k in stats.keys()])
                values = list(stats.values()) + [date]
                cursor.execute(
                    f"UPDATE daily_statistics SET {update_fields} WHERE statistics_date = ?",
                    values
                )
            else:
                # Create new
                columns = ", ".join(stats.keys())
                placeholders = ", ".join(["?" for _ in stats])
                values = list(stats.values())
                cursor.execute(
                    f"""INSERT INTO daily_statistics (statistics_date, {columns})
                       VALUES (?, {placeholders})""",
                    [date] + values
                )
            
            conn.commit()
        
        except Exception as e:
            logger.error(f"Failed to update daily statistics: {e}")

    @staticmethod
    def log_api_status(status: str, error_message: str = None) -> None:
        """
        Log API status.
        
        Args:
            status: API status (success, error, offline, etc.)
            error_message: Error message if applicable
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO api_status_log (status, error_message) VALUES (?, ?)",
                (status, error_message)
            )
            conn.commit()
        
        except Exception as e:
            logger.error(f"Failed to log API status: {e}")

    @staticmethod
    def get_last_api_check() -> Optional[datetime]:
        """
        Get timestamp of last successful API check.
        
        Returns:
            Datetime of last check or None
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "SELECT MAX(timestamp) FROM api_status_log WHERE status = 'success'"
            )
            result = cursor.fetchone()
            
            if result and result[0]:
                return datetime.fromisoformat(result[0])
            
            return None
        
        except Exception as e:
            logger.error(f"Failed to get last API check: {e}")
            return None

    @staticmethod
    def cleanup_old_data(days_to_keep: int = 90) -> None:
        """
        Clean up old data from database.
        
        Args:
            days_to_keep: Number of days of data to keep
        """
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor()
        
        try:
            cutoff_date = datetime.now().isoformat().split('T')[0]
            
            # Delete old records
            cursor.execute(
                """DELETE FROM monitoring_sessions 
                   WHERE session_date < date('now', f'-{days_to_keep} days')"""
            )
            
            cursor.execute(
                """DELETE FROM api_status_log 
                   WHERE timestamp < datetime('now', f'-{days_to_keep} days')"""
            )
            
            conn.commit()
            logger.info(f"Cleaned up data older than {days_to_keep} days")
        
        except Exception as e:
            logger.error(f"Failed to cleanup old data: {e}")
