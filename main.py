"""
Main application entry point for Hubstaff Guardian.
Initializes and runs the application.
"""

import sys
import os
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import QTimer

from src.config.constants import APP_NAME, APP_VERSION
from src.config.settings import AppSettings
from src.utils import setup_logging, LoggerMixin
from src.database import Database
from src.monitoring import MonitoringEngine, MonitoringState
from src.ui import MainWindow
from src.ui.onboarding import OnboardingWizard
from src.alerts import AlertManager

logger = setup_logging(__name__)


class HubstaffGuardianApp(LoggerMixin):
    """
    Main application class.
    Manages application lifecycle and components.
    """
    
    def __init__(self):
        """Initialize the application."""
        self.app = QApplication.instance() or QApplication(sys.argv)
        self.monitoring_engine: Optional[MonitoringEngine] = None
        self.main_window: Optional[MainWindow] = None
        self.onboarding_wizard: Optional[OnboardingWizard] = None
        
        self.logger.info(f"Initializing {APP_NAME} v{APP_VERSION}")
    
    def check_first_run(self) -> bool:
        """
        Check if this is the first run.
        
        Returns:
            True if first run, False otherwise
        """
        return not AppSettings.is_onboarded()
    
    def show_onboarding(self) -> bool:
        """
        Show onboarding wizard.
        
        Returns:
            True if onboarding completed, False otherwise
        """
        try:
            self.onboarding_wizard = OnboardingWizard()
            self.onboarding_wizard.completed.connect(self.on_onboarding_complete)
            self.onboarding_wizard.exec()
            return AppSettings.is_onboarded()
        except Exception as e:
            self.logger.error(f"Onboarding error: {e}")
            QMessageBox.critical(
                None,
                "Onboarding Error",
                f"Failed to complete onboarding: {e}"
            )
            return False
    
    def on_onboarding_complete(self) -> None:
        """Handle onboarding completion."""
        self.logger.info("Onboarding completed, starting main application")
        self.start_main_application()
    
    def start_main_application(self) -> None:
        """Start the main application."""
        try:
            # Initialize database
            Database.initialize()
            self.logger.info("Database initialized")
            
            # Create monitoring engine
            self.monitoring_engine = MonitoringEngine()
            
            # Initialize with stored token
            token = AppSettings.get_api_token()
            if not self.monitoring_engine.initialize(token):
                QMessageBox.critical(
                    None,
                    "Initialization Error",
                    "Failed to initialize monitoring engine. Please check your API token."
                )
                sys.exit(1)
            
            # Create main window
            self.main_window = MainWindow(self.monitoring_engine)
            
            # Setup monitoring engine callbacks
            self.setup_monitoring_callbacks()
            
            # Start monitoring
            self.monitoring_engine.start()
            self.logger.info("Monitoring engine started")
            
            # Show window or minimize to tray
            if not self.app.isSessionRestored():
                self.main_window.show()
            
            self.logger.info(f"{APP_NAME} application started successfully")
        
        except Exception as e:
            self.logger.error(f"Failed to start main application: {e}", exc_info=True)
            QMessageBox.critical(
                None,
                "Startup Error",
                f"Failed to start application: {e}"
            )
            sys.exit(1)
    
    def setup_monitoring_callbacks(self) -> None:
        """Setup callbacks from monitoring engine to UI."""
        if not self.monitoring_engine or not self.main_window:
            return
        
        # Status change callback
        def on_status_change(status, message):
            self.logger.debug(f"Status changed: {status.value} - {message}")
            # Update UI status indicator (handled by update timer)
        
        # State change callback
        def on_state_change(state, message):
            self.logger.info(f"Monitoring state: {state.value} - {message}")
            # Update UI (handled by update timer)
        
        # Alert callback
        def on_alert(alert_level, message, gap_duration):
            self.logger.warning(f"Alert Level {alert_level.value}: {message} (gap: {gap_duration}s)")
            # Show alert in UI (could be enhanced with pop-ups)
        
        self.monitoring_engine.register_status_callback(on_status_change)
        self.monitoring_engine.register_monitoring_state_callback(on_state_change)
        self.monitoring_engine.alert_manager.register_alert_callback(on_alert)
    
    def run(self) -> int:
        """
        Run the application.
        
        Returns:
            Exit code
        """
        try:
            # Check if first run
            if self.check_first_run():
                self.logger.info("First run detected, showing onboarding wizard")
                if not self.show_onboarding():
                    self.logger.info("Onboarding cancelled by user")
                    return 1
            else:
                # Normal startup
                self.start_main_application()
            
            # Run application event loop
            self.logger.debug("Starting application event loop")
            return self.app.exec()
        
        except KeyboardInterrupt:
            self.logger.info("Application interrupted by user")
            self.cleanup()
            return 0
        
        except Exception as e:
            self.logger.error(f"Unhandled exception: {e}", exc_info=True)
            QMessageBox.critical(
                None,
                "Error",
                f"An unexpected error occurred: {e}"
            )
            return 1
    
    def cleanup(self) -> None:
        """Cleanup resources."""
        try:
            if self.monitoring_engine and self.monitoring_engine.is_running:
                self.logger.info("Stopping monitoring engine")
                self.monitoring_engine.stop()
            
            self.logger.info("Application cleanup complete")
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")


def main() -> int:
    """
    Main entry point.
    
    Returns:
        Exit code
    """
    try:
        app = HubstaffGuardianApp()
        return app.run()
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        logging.exception("Unhandled exception in main")
        return 1


if __name__ == "__main__":
    sys.exit(main())
