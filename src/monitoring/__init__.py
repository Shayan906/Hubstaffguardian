"""
Monitoring engine module.
Core logic for monitoring Hubstaff tracking status and detecting anomalies.
"""

import threading
import time
from datetime import datetime, timedelta
from typing import Optional, Callable, Dict, Any
from enum import Enum

from ..config.constants import (
    TrackingStatus, AlertLevel, TIMEZONE,
    MONITORING_START_HOUR, MONITORING_END_HOUR, MONITORING_DAYS,
    MAIN_CHECK_INTERVAL, VALIDATION_DELAY, MAX_API_RETRIES
)
from ..api import HubstaffAPIClient, HubstaffAPIError
from ..database import Database
from ..alerts import AlertManager
from ..utils import setup_logging, get_pkt_time, format_duration

logger = setup_logging(__name__)


class MonitoringState(Enum):
    """Monitoring engine states."""
    INITIALIZING = "initializing"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"


class MonitoringEngine:
    """
    Core monitoring engine for Hubstaff Guardian.
    Manages tracking status monitoring, gap detection, and alert management.
    """

    def __init__(self):
        """Initialize monitoring engine."""
        self.state = MonitoringState.INITIALIZING
        self.is_running = False
        self.monitoring_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        
        self.api_client: Optional[HubstaffAPIClient] = None
        self.alert_manager = AlertManager()
        
        self.current_tracking_status = TrackingStatus.UNKNOWN
        self.last_check_time = datetime.now()
        self.last_api_success_time: Optional[datetime] = None
        self.consecutive_api_failures = 0
        self.status_stability_checks = {}  # Track status confirmation count
        
        self.current_session_id: Optional[int] = None
        self.current_project = None
        self.current_task = None
        self.tracking_gap_confirmed = False
        self.gap_validation_timer: Optional[datetime] = None
        
        # Status change callbacks
        self._status_callbacks: list[Callable] = []
        self._monitoring_state_callbacks: list[Callable] = []
        
        logger.info("Monitoring engine initialized")

    def register_status_callback(self, callback: Callable) -> None:
        """
        Register callback for tracking status changes.
        
        Args:
            callback: Function(status, message) to call on status change
        """
        self._status_callbacks.append(callback)

    def register_monitoring_state_callback(self, callback: Callable) -> None:
        """
        Register callback for monitoring state changes.
        
        Args:
            callback: Function(state, message) to call on state change
        """
        self._monitoring_state_callbacks.append(callback)

    def _notify_status_change(self, status: TrackingStatus, message: str = "") -> None:
        """Notify callbacks of status change."""
        for callback in self._status_callbacks:
            try:
                callback(status, message)
            except Exception as e:
                logger.error(f"Error calling status callback: {e}")

    def _notify_state_change(self, state: MonitoringState, message: str = "") -> None:
        """Notify callbacks of state change."""
        self.state = state
        for callback in self._monitoring_state_callbacks:
            try:
                callback(state, message)
            except Exception as e:
                logger.error(f"Error calling state callback: {e}")

    def initialize(self, token: Optional[str] = None) -> bool:
        """
        Initialize the monitoring engine.
        
        Args:
            token: API token (optional, uses stored if not provided)
        
        Returns:
            True if initialization successful
        """
        try:
            self.api_client = HubstaffAPIClient(token)
            
            # Validate token
            if not self.api_client.validate_token():
                logger.error("Failed to validate API token")
                self._notify_state_change(MonitoringState.ERROR, "Invalid API token")
                return False
            
            # Get user info
            user_info = self.api_client.get_me()
            if not user_info:
                logger.error("Failed to retrieve user information")
                self._notify_state_change(MonitoringState.ERROR, "Failed to get user info")
                return False
            
            # Initialize database
            try:
                Database.initialize()
            except Exception as e:
                logger.error(f"Failed to initialize database: {e}")
                return False
            
            logger.info("Monitoring engine initialized successfully")
            return True
        
        except Exception as e:
            logger.error(f"Initialization error: {e}")
            self._notify_state_change(MonitoringState.ERROR, str(e))
            return False

    def start(self) -> None:
        """Start the monitoring engine."""
        if self.is_running:
            logger.warning("Monitoring engine already running")
            return
        
        self.is_running = True
        self._stop_event.clear()
        self._pause_event.clear()
        
        # Create today's session
        today = datetime.now().strftime("%Y-%m-%d")
        self.current_session_id = Database.create_or_get_session(today)
        
        # Start monitoring thread
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            daemon=True,
            name="MonitoringEngine"
        )
        self.monitoring_thread.start()
        
        logger.info("Monitoring engine started")
        self._notify_state_change(MonitoringState.RUNNING, "Monitoring started")

    def stop(self) -> None:
        """Stop the monitoring engine."""
        if not self.is_running:
            logger.warning("Monitoring engine not running")
            return
        
        self.is_running = False
        self._stop_event.set()
        
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        
        # Stop alert sounds
        self.alert_manager.stop_sound()
        
        logger.info("Monitoring engine stopped")
        self._notify_state_change(MonitoringState.STOPPED, "Monitoring stopped")

    def pause(self) -> None:
        """Pause monitoring (e.g., during lunch break)."""
        self._pause_event.set()
        logger.info("Monitoring paused")
        self._notify_state_change(MonitoringState.PAUSED, "Monitoring paused")

    def resume(self) -> None:
        """Resume monitoring."""
        self._pause_event.clear()
        logger.info("Monitoring resumed")
        self._notify_state_change(MonitoringState.RUNNING, "Monitoring resumed")

    def is_monitoring_time(self, current_time: Optional[datetime] = None) -> bool:
        """
        Check if current time is within monitoring window.
        
        Args:
            current_time: Time to check (uses current PKT time if not provided)
        
        Returns:
            True if within monitoring window
        """
        if current_time is None:
            current_time = get_pkt_time()
        
        # Check day
        current_weekday = current_time.weekday()
        if current_weekday == 6:  # Saturday
            return False
        
        if current_weekday not in MONITORING_DAYS:
            return False
        
        # Check time
        current_hour = current_time.hour
        if not (MONITORING_START_HOUR <= current_hour < MONITORING_END_HOUR):
            return False
        
        return True

    def should_run_check(self) -> bool:
        """
        Determine if monitoring check should run.
        Respects pause state and monitoring schedule.
        
        Returns:
            True if check should run
        """
        # Check if paused
        if self._pause_event.is_set():
            return False
        
        # Check if within monitoring time
        if not self.is_monitoring_time():
            return False
        
        return True

    def _monitoring_loop(self) -> None:
        """Main monitoring loop (runs in separate thread)."""
        logger.info("Monitoring loop started")
        
        while self.is_running and not self._stop_event.is_set():
            try:
                if self.should_run_check():
                    self._check_tracking_status()
                
                # Sleep before next check
                time.sleep(MAIN_CHECK_INTERVAL)
            
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                self._notify_state_change(MonitoringState.ERROR, str(e))
                time.sleep(MAIN_CHECK_INTERVAL)
        
        logger.info("Monitoring loop ended")

    def _check_tracking_status(self) -> None:
        """
        Perform a tracking status check.
        This is the main monitoring logic.
        """
        try:
            # Get current tracking status from API
            status = self._get_tracking_status()
            
            # Update API success tracking
            if status != TrackingStatus.OFFLINE and status != TrackingStatus.NO_INTERNET:
                self.last_api_success_time = datetime.now()
                self.consecutive_api_failures = 0
            else:
                self.consecutive_api_failures += 1
            
            # Log to database
            Database.log_tracking_event(
                self.current_session_id,
                "status_check",
                status.value,
                f"API failures: {self.consecutive_api_failures}"
            )
            
            # Handle status change
            if status != self.current_tracking_status:
                self._handle_tracking_status_change(status)
            
            # Handle active vs stopped
            if status == TrackingStatus.ACTIVE:
                self._handle_tracking_active()
            elif status == TrackingStatus.STOPPED:
                self._handle_tracking_stopped()
            elif status == TrackingStatus.OFFLINE:
                self._handle_offline()
            
            self.last_check_time = datetime.now()
        
        except Exception as e:
            logger.error(f"Error during tracking status check: {e}")

    def _get_tracking_status(self) -> TrackingStatus:
        """
        Get current tracking status from API with retries.
        
        Returns:
            Current tracking status
        """
        if not self.api_client:
            return TrackingStatus.UNKNOWN
        
        try:
            return self.api_client.get_tracking_status()
        
        except HubstaffAPIError as e:
            if self.consecutive_api_failures > MAX_API_RETRIES:
                logger.error(f"Max API retries exceeded: {e}")
                return TrackingStatus.OFFLINE
            
            logger.warning(f"API error during status check: {e}")
            return self.current_tracking_status or TrackingStatus.OFFLINE

    def _handle_tracking_status_change(self, new_status: TrackingStatus) -> None:
        """
        Handle tracking status change.
        
        Args:
            new_status: New tracking status
        """
        old_status = self.current_tracking_status
        self.current_tracking_status = new_status
        
        logger.info(f"Tracking status changed: {old_status.value} -> {new_status.value}")
        self._notify_status_change(new_status, f"Status changed to {new_status.value}")

    def _handle_tracking_active(self) -> None:
        """Handle tracking is active state."""
        if self.tracking_gap_confirmed:
            # Tracking has resumed after a gap
            self._on_tracking_resumed()
        
        # Clear gap confirmation
        self.tracking_gap_confirmed = False
        self.gap_validation_timer = None

    def _handle_tracking_stopped(self) -> None:
        """Handle tracking is stopped state."""
        if self.tracking_gap_confirmed:
            # Gap already confirmed, update alert level
            alert_level = self.alert_manager.get_alert_level()
            new_level = self._determine_alert_level()
            
            if new_level != alert_level:
                self.alert_manager.update_alert_level(new_level, self.current_session_id)
                
                if self.alert_manager.should_show_alert(new_level):
                    self.alert_manager.trigger_alert(new_level, self.current_session_id)
        else:
            # Gap not yet confirmed, start validation timer
            if self.gap_validation_timer is None:
                self.gap_validation_timer = datetime.now()
                logger.debug(f"Gap detected, starting {VALIDATION_DELAY}s validation timer")
                Database.log_tracking_event(
                    self.current_session_id,
                    "gap_detected",
                    TrackingStatus.STOPPED.value
                )
            
            # Check if validation period has passed
            elapsed = (datetime.now() - self.gap_validation_timer).total_seconds()
            if elapsed > VALIDATION_DELAY:
                self._confirm_tracking_gap()

    def _handle_offline(self) -> None:
        """Handle Hubstaff offline state."""
        logger.warning("Hubstaff appears to be offline or unreachable")
        self._notify_status_change(
            TrackingStatus.OFFLINE,
            "Cannot reach Hubstaff API"
        )

    def _confirm_tracking_gap(self) -> None:
        """Confirm a tracking gap after validation period."""
        if self.tracking_gap_confirmed:
            return
        
        self.tracking_gap_confirmed = True
        self.gap_validation_timer = None
        
        gap_start = self.gap_validation_timer or datetime.now()
        self.alert_manager.update_tracking_gap(gap_start, self.current_session_id)
        
        logger.warning("Tracking gap confirmed")
        Database.log_tracking_event(
            self.current_session_id,
            "gap_confirmed",
            TrackingStatus.STOPPED.value
        )
        
        # Trigger initial alert
        alert_level = self._determine_alert_level()
        self.alert_manager.update_alert_level(alert_level, self.current_session_id)
        self.alert_manager.trigger_alert(alert_level, self.current_session_id)

    def _determine_alert_level(self) -> AlertLevel:
        """
        Determine appropriate alert level based on gap duration.
        
        Returns:
            Alert level
        """
        return self.alert_manager.get_alert_level()

    def _on_tracking_resumed(self) -> None:
        """Handle tracking resumed after a gap."""
        gap_duration = self.alert_manager.get_gap_duration()
        logger.info(f"Tracking resumed after {format_duration(gap_duration)} gap")
        
        # Resolve gap in database
        self.alert_manager.resolve_gap(datetime.now(), self.current_session_id)
        
        Database.log_tracking_event(
            self.current_session_id,
            "gap_resolved",
            TrackingStatus.ACTIVE.value,
            f"Gap duration: {gap_duration}s"
        )

    def get_monitoring_summary(self) -> Dict[str, Any]:
        """
        Get current monitoring status summary.
        
        Returns:
            Dictionary with monitoring information
        """
        pkt_time = get_pkt_time()
        
        return {
            'engine_state': self.state.value,
            'is_running': self.is_running,
            'tracking_status': self.current_tracking_status.value,
            'monitoring_time': self.is_monitoring_time(pkt_time),
            'pkt_time': pkt_time.strftime("%Y-%m-%d %H:%M:%S"),
            'pkt_timezone': TIMEZONE,
            'alert_level': self.alert_manager.current_alert_level.value,
            'gap_duration': self.alert_manager.get_gap_duration(),
            'api_ok': self.consecutive_api_failures == 0,
            'last_check': self.last_check_time.strftime("%H:%M:%S"),
            'alert_summary': self.alert_manager.get_alert_summary()
        }
