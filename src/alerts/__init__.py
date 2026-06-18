"""
Alert system module.
Manages alert escalation, notifications, and sounds.
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Optional, Callable, List
from enum import Enum
from pathlib import Path
import threading
import time

from ..config.constants import (
    AlertLevel, ALERT_MESSAGES, TrackingStatus,
    ALERT_LEVEL_1_THRESHOLD, ALERT_LEVEL_2_THRESHOLD,
    ALERT_LEVEL_3_THRESHOLD, ALERT_LEVEL_4_THRESHOLD
)
from ..database import Database
from ..utils import setup_logging, format_duration

logger = setup_logging(__name__)


class AlertManager:
    """
    Manages alert escalation, tracking, and notifications.
    Handles alert state and sound playback.
    """

    def __init__(self):
        """Initialize alert manager."""
        self.current_alert_level = AlertLevel.NONE
        self.current_gap_start: Optional[datetime] = None
        self.current_gap_id: Optional[int] = None
        self.alert_start_time: Optional[datetime] = None
        self.last_alert_level_change = datetime.now()
        self.sound_playing = False
        self._alert_callbacks: List[Callable] = []
        self._sound_thread: Optional[threading.Thread] = None
        self._stop_sound = threading.Event()

    def register_alert_callback(self, callback: Callable) -> None:
        """
        Register a callback to be called when alert state changes.
        
        Args:
            callback: Callback function that receives (alert_level, message, gap_duration)
        """
        self._alert_callbacks.append(callback)

    def _notify_callbacks(self, alert_level: AlertLevel, message: str, gap_duration: int = 0) -> None:
        """Notify all registered callbacks."""
        for callback in self._alert_callbacks:
            try:
                callback(alert_level, message, gap_duration)
            except Exception as e:
                logger.error(f"Error calling alert callback: {e}")

    def update_tracking_gap(self, gap_start: datetime, session_id: int) -> None:
        """
        Update that tracking gap has been detected.
        
        Args:
            gap_start: Time when gap started
            session_id: Session ID for database logging
        """
        self.current_gap_start = gap_start
        self.current_gap_id = Database.record_tracking_gap(session_id, gap_start)
        self.alert_start_time = datetime.now()
        logger.info(f"Tracking gap started at {gap_start}")

    def get_gap_duration(self) -> int:
        """
        Get current gap duration in seconds.
        
        Returns:
            Gap duration in seconds
        """
        if self.current_gap_start:
            return int((datetime.now() - self.current_gap_start).total_seconds())
        return 0

    def get_alert_level(self) -> AlertLevel:
        """
        Determine appropriate alert level based on gap duration.
        
        Returns:
            Current alert level
        """
        gap_duration = self.get_gap_duration()
        
        if gap_duration >= ALERT_LEVEL_4_THRESHOLD:
            return AlertLevel.LEVEL_4
        elif gap_duration >= ALERT_LEVEL_3_THRESHOLD:
            return AlertLevel.LEVEL_3
        elif gap_duration >= ALERT_LEVEL_2_THRESHOLD:
            return AlertLevel.LEVEL_2
        elif gap_duration >= ALERT_LEVEL_1_THRESHOLD:
            return AlertLevel.LEVEL_1
        else:
            return AlertLevel.NONE

    def update_alert_level(self, new_level: AlertLevel, session_id: int) -> bool:
        """
        Update alert level and handle level changes.
        
        Args:
            new_level: New alert level
            session_id: Session ID for database logging
        
        Returns:
            True if level changed, False otherwise
        """
        if new_level == self.current_alert_level:
            return False
        
        old_level = self.current_alert_level
        self.current_alert_level = new_level
        self.last_alert_level_change = datetime.now()
        
        # Log alert to database
        if new_level != AlertLevel.NONE:
            gap_duration = self.get_gap_duration()
            message = ALERT_MESSAGES.get(new_level, "Alert")
            logger.warning(f"Alert Level {new_level.value}: {message} (gap: {format_duration(gap_duration)})")
            
            # Database logging
            try:
                Database.log_alert(session_id, new_level, message)
            except Exception as e:
                logger.error(f"Failed to log alert: {e}")
        
        logger.info(f"Alert level changed: {old_level.name} -> {new_level.name}")
        return True

    def resolve_gap(self, gap_end: datetime, session_id: int) -> None:
        """
        Resolve a tracking gap (tracking resumed).
        
        Args:
            gap_end: Time when gap ended
            session_id: Session ID for database logging
        """
        if self.current_gap_id:
            try:
                Database.resolve_tracking_gap(self.current_gap_id, gap_end)
            except Exception as e:
                logger.error(f"Failed to resolve gap: {e}")
        
        gap_duration = self.get_gap_duration()
        logger.info(f"Tracking gap resolved after {format_duration(gap_duration)}")
        
        # Log recovery event if we had a gap
        if self.current_gap_id:
            try:
                from ..database import DatabaseConnection
                conn = DatabaseConnection.get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO recovery_events (gap_id, recovery_type) VALUES (?, ?)",
                    (self.current_gap_id, 'user_action')
                )
                conn.commit()
            except Exception as e:
                logger.error(f"Failed to log recovery event: {e}")
        
        # Clear alert state
        self.current_alert_level = AlertLevel.NONE
        self.current_gap_start = None
        self.current_gap_id = None
        self.alert_start_time = None
        
        # Notify callbacks
        self._notify_callbacks(
            AlertLevel.NONE,
            ALERT_MESSAGES.get('recovered', 'Tracking restored'),
            0
        )
        
        # Stop any playing sounds
        self.stop_sound()

    def trigger_alert(self, alert_level: AlertLevel, session_id: int) -> None:
        """
        Trigger an alert at specific level.
        
        Args:
            alert_level: Alert level to trigger
            session_id: Session ID for database logging
        """
        if alert_level == AlertLevel.NONE:
            return
        
        gap_duration = self.get_gap_duration()
        message = ALERT_MESSAGES.get(alert_level, f"Alert Level {alert_level.value}")
        
        # Notify callbacks
        self._notify_callbacks(alert_level, message, gap_duration)
        
        # Play sound for level 2 and above
        if alert_level.value >= AlertLevel.LEVEL_2.value:
            self.play_sound(repeat=alert_level == AlertLevel.LEVEL_4)

    def play_sound(self, repeat: bool = False) -> None:
        """
        Play alert sound.
        
        Args:
            repeat: Whether to repeat sound continuously (for level 4)
        """
        if self.sound_playing:
            return
        
        def play_sound_thread():
            """Thread function to play sound."""
            try:
                self.sound_playing = True
                self._stop_sound.clear()
                
                # Try to use Windows beep
                import winsound
                
                if repeat:
                    # Play sound repeatedly with pauses
                    while not self._stop_sound.is_set():
                        try:
                            winsound.Beep(1000, 500)  # 1000 Hz, 500ms
                            time.sleep(1)  # 1 second pause between beeps
                        except Exception as e:
                            logger.error(f"Error playing sound: {e}")
                            break
                else:
                    # Play sound once
                    winsound.Beep(1000, 500)  # 1000 Hz, 500ms
            
            except ImportError:
                logger.warning("winsound module not available, skipping sound alert")
            except Exception as e:
                logger.error(f"Failed to play sound: {e}")
            finally:
                self.sound_playing = False

        if not self.sound_playing:
            self._sound_thread = threading.Thread(target=play_sound_thread, daemon=True)
            self._sound_thread.start()

    def stop_sound(self) -> None:
        """Stop any currently playing sound."""
        self._stop_sound.set()
        if self._sound_thread:
            self._sound_thread.join(timeout=2)
            self._sound_thread = None
        self.sound_playing = False

    def should_show_alert(self, alert_level: AlertLevel, allow_same_level: bool = False) -> bool:
        """
        Determine if alert should be shown.
        Prevents alert spam.
        
        Args:
            alert_level: Alert level to check
            allow_same_level: Whether to allow showing same level again
        
        Returns:
            True if alert should be shown
        """
        # Always show if no current alert
        if self.current_alert_level == AlertLevel.NONE:
            return True
        
        # Show if level increased
        if alert_level.value > self.current_alert_level.value:
            return True
        
        # Show same level only after time has passed
        if alert_level == self.current_alert_level and allow_same_level:
            time_since_last = (datetime.now() - self.last_alert_level_change).total_seconds()
            return time_since_last > 60  # Show same level every 60 seconds
        
        return False

    def get_alert_summary(self) -> dict:
        """
        Get current alert status summary.
        
        Returns:
            Dictionary with alert information
        """
        return {
            'alert_level': self.current_alert_level,
            'gap_duration_seconds': self.get_gap_duration(),
            'gap_start': self.current_gap_start,
            'sound_playing': self.sound_playing,
            'message': ALERT_MESSAGES.get(
                self.current_alert_level,
                "No alert" if self.current_alert_level == AlertLevel.NONE else f"Level {self.current_alert_level.value}"
            )
        }
