"""
Core UI module for Hubstaff Guardian.
PyQt6-based user interface components.
"""

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTabWidget, QTableWidget, QTableWidgetItem,
    QLineEdit, QDialog, QMessageBox, QSystemTrayIcon, QMenu, QComboBox,
    QStatusBar, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject, QThread, QSize
from PyQt6.QtGui import QIcon, QColor, QFont, QPixmap
from PyQt6.QtMultimedia import QSoundEffect
from pathlib import Path
from datetime import datetime
from typing import Optional, Callable

from ..config.constants import (
    APP_NAME, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT,
    TrackingStatus, AlertLevel, TIMEZONE
)
from ..monitoring import MonitoringEngine, MonitoringState
from ..utils import setup_logging, format_duration, get_pkt_time

logger = setup_logging(__name__)


class StatusIndicator(QWidget):
    """Visual status indicator with color coding."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.status = TrackingStatus.UNKNOWN
        self.setFixedSize(24, 24)
    
    def set_status(self, status: TrackingStatus) -> None:
        """Set the status to display."""
        self.status = status
        self.update()
    
    def paintEvent(self, event):
        """Paint the status indicator."""
        from PyQt6.QtGui import QPainter, QBrush
        
        painter = QPainter(self)
        
        # Determine color based on status
        if self.status == TrackingStatus.ACTIVE:
            color = QColor(34, 197, 94)  # Green
        elif self.status == TrackingStatus.STOPPED:
            color = QColor(234, 179, 8)  # Yellow
        elif self.status == TrackingStatus.OFFLINE:
            color = QColor(239, 68, 68)  # Red
        else:
            color = QColor(107, 114, 128)  # Gray
        
        painter.setBrush(QBrush(color))
        painter.drawEllipse(0, 0, 24, 24)
        painter.end()


class MainWindow(QMainWindow):
    """Main application window for Hubstaff Guardian."""
    
    def __init__(self, monitoring_engine: MonitoringEngine):
        super().__init__()
        self.monitoring_engine = monitoring_engine
        self.setup_ui()
        self.setup_tray_icon()
        self.setup_timers()
        
        logger.info("Main window initialized")
    
    def setup_ui(self) -> None:
        """Setup the user interface."""
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Create tabs
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Dashboard tab
        self.setup_dashboard_tab()
        
        # Statistics tab
        self.setup_statistics_tab()
        
        # Settings tab
        self.setup_settings_tab()
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        # Apply styling
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QTabWidget::pane {
                border: 1px solid #dee2e6;
            }
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0b5ed7;
            }
            QLabel {
                color: #212529;
            }
        """)
    
    def setup_dashboard_tab(self) -> None:
        """Setup dashboard tab."""
        dashboard_widget = QWidget()
        layout = QVBoxLayout(dashboard_widget)
        
        # Real-time status section
        status_layout = QHBoxLayout()
        
        # Tracking status
        status_layout.addWidget(QLabel("Tracking Status:"))
        self.status_indicator = StatusIndicator()
        status_layout.addWidget(self.status_indicator)
        self.status_label = QLabel("Unknown")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        layout.addLayout(status_layout)
        
        # Current time
        time_layout = QHBoxLayout()
        time_layout.addWidget(QLabel(f"Current Time ({TIMEZONE}):"))
        self.time_label = QLabel()
        self.time_label.setFont(QFont("Courier", 10))
        time_layout.addWidget(self.time_label)
        time_layout.addStretch()
        layout.addLayout(time_layout)
        
        # Monitoring status
        monitoring_layout = QHBoxLayout()
        monitoring_layout.addWidget(QLabel("Monitoring:"))
        self.monitoring_status_label = QLabel("Not running")
        monitoring_layout.addWidget(self.monitoring_status_label)
        
        self.pause_button = QPushButton("Pause Monitoring")
        self.pause_button.clicked.connect(self.on_pause_clicked)
        monitoring_layout.addWidget(self.pause_button)
        
        monitoring_layout.addStretch()
        layout.addLayout(monitoring_layout)
        
        # Alert level
        alert_layout = QHBoxLayout()
        alert_layout.addWidget(QLabel("Alert Level:"))
        self.alert_level_label = QLabel("None")
        alert_layout.addWidget(self.alert_level_label)
        alert_layout.addStretch()
        layout.addLayout(alert_layout)
        
        # Gap duration
        gap_layout = QHBoxLayout()
        gap_layout.addWidget(QLabel("Current Gap Duration:"))
        self.gap_duration_label = QLabel("0s")
        self.gap_duration_label.setFont(QFont("Courier", 10))
        gap_layout.addWidget(self.gap_duration_label)
        gap_layout.addStretch()
        layout.addLayout(gap_layout)
        
        layout.addStretch()
        self.tabs.addTab(dashboard_widget, "Dashboard")
    
    def setup_statistics_tab(self) -> None:
        """Setup statistics tab."""
        stats_widget = QWidget()
        layout = QVBoxLayout(stats_widget)
        
        # Daily stats
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(2)
        self.stats_table.setHorizontalHeaderLabels(["Metric", "Value"])
        layout.addWidget(self.stats_table)
        
        self.tabs.addTab(stats_widget, "Statistics")
    
    def setup_settings_tab(self) -> None:
        """Setup settings tab."""
        settings_widget = QWidget()
        layout = QVBoxLayout(settings_widget)
        
        layout.addWidget(QLabel("Settings"))
        layout.addStretch()
        
        # Exit button
        exit_button = QPushButton("Exit Application")
        exit_button.clicked.connect(self.close)
        layout.addWidget(exit_button)
        
        self.tabs.addTab(settings_widget, "Settings")
    
    def setup_tray_icon(self) -> None:
        """Setup system tray icon."""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Create tray menu
        tray_menu = QMenu()
        
        show_action = tray_menu.addAction("Show")
        show_action.triggered.connect(self.show_normal)
        
        pause_action = tray_menu.addAction("Pause Monitoring")
        pause_action.triggered.connect(self.on_pause_clicked)
        
        tray_menu.addSeparator()
        
        exit_action = tray_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
    
    def setup_timers(self) -> None:
        """Setup UI update timers."""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_ui)
        self.update_timer.start(1000)  # Update every second
    
    def update_ui(self) -> None:
        """Update UI elements."""
        try:
            # Update time
            pkt_time = get_pkt_time()
            self.time_label.setText(pkt_time.strftime("%Y-%m-%d %H:%M:%S"))
            
            # Get monitoring summary
            summary = self.monitoring_engine.get_monitoring_summary()
            
            # Update status indicator
            status = TrackingStatus(summary['tracking_status'])
            self.status_indicator.set_status(status)
            self.status_label.setText(status.value.replace('_', ' ').title())
            
            # Update monitoring status
            if summary['is_running']:
                self.monitoring_status_label.setText(
                    f"Active ({summary['engine_state'].replace('_', ' ').title()})"
                )
            else:
                self.monitoring_status_label.setText("Inactive")
            
            # Update alert level
            alert_level = AlertLevel(summary['alert_level'])
            self.alert_level_label.setText(f"Level {alert_level.value}")
            
            # Update gap duration
            gap_duration = summary['gap_duration']
            self.gap_duration_label.setText(format_duration(gap_duration))
            
            # Update status bar
            self.status_bar.showMessage(
                f"{summary['tracking_status'].title()} | "
                f"Alert: Level {summary['alert_level']} | "
                f"Last check: {summary['last_check']}"
            )
        
        except Exception as e:
            logger.error(f"Error updating UI: {e}")
    
    def on_pause_clicked(self) -> None:
        """Handle pause button click."""
        if self.monitoring_engine.state == MonitoringState.PAUSED:
            self.monitoring_engine.resume()
            self.pause_button.setText("Pause Monitoring")
        else:
            self.monitoring_engine.pause()
            self.pause_button.setText("Resume Monitoring")
    
    def show_normal(self) -> None:
        """Show window normally."""
        self.showNormal()
        self.activateWindow()
    
    def closeEvent(self, event) -> None:
        """Handle window close event."""
        if self.tray_icon.isVisible():
            self.hide()
            event.ignore()
        else:
            event.accept()
