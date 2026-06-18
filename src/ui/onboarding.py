"""
Onboarding module for initial setup and authentication.
Handles first-time user configuration and token validation.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QProgressBar, QWizard, QWizardPage,
    QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon

from ..api import HubstaffAPIClient, HubstaffAPIError
from ..config.settings import AppSettings
from ..utils import setup_logging

logger = setup_logging(__name__)


class OnboardingWizard(QWizard):
    """
    Wizard for first-time application setup.
    Guides user through authentication and basic configuration.
    """
    
    completed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Hubstaff Guardian - Setup Wizard")
        self.setGeometry(100, 100, 600, 500)
        
        # Add pages
        self.setPage(0, WelcomePage(self))
        self.setPage(1, TokenAuthenticationPage(self))
        self.setPage(2, VerificationPage(self))
        self.setPage(3, CompletionPage(self))
        
        self.finished.connect(self.on_wizard_finished)
        
        logger.info("Onboarding wizard created")
    
    def on_wizard_finished(self, result):
        """Handle wizard completion."""
        if result == QDialog.DialogCode.Accepted:
            logger.info("Onboarding completed successfully")
            self.completed.emit()
        else:
            logger.info("Onboarding cancelled")


class WelcomePage(QWizardPage):
    """Welcome page of the setup wizard."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Welcome to Hubstaff Guardian")
        self.setSubTitle(
            "This wizard will help you set up Hubstaff Guardian.\n"
            "Never forget to track your work time again!"
        )
        
        layout = QVBoxLayout()
        
        description = QLabel(
            "Hubstaff Guardian ensures that your work time is always tracked by:\n"
            "• Monitoring Hubstaff tracking status in real-time\n"
            "• Detecting when tracking accidentally stops\n"
            "• Alerting you with escalating notifications\n"
            "• Running automatically with Windows\n"
            "\n"
            "To get started, you'll need a Hubstaff Personal Access Token.\n"
            "You can create one in your Hubstaff account settings."
        )
        description.setWordWrap(True)
        layout.addWidget(description)
        
        layout.addStretch()
        self.setLayout(layout)


class TokenAuthenticationPage(QWizardPage):
    """Token authentication page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Enter API Token")
        self.setSubTitle(
            "Enter your Hubstaff Personal Access Token.\n"
            "This token will be stored securely on your computer."
        )
        
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Personal Access Token:"))
        
        self.token_input = QLineEdit()
        self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.token_input.setPlaceholderText("Paste your token here...")
        self.token_input.setMinimumHeight(40)
        layout.addWidget(self.token_input)
        
        help_text = QLabel(
            "To get your Personal Access Token:\n"
            "1. Go to Hubstaff.com and log in\n"
            "2. Click on your profile → Account Settings\n"
            "3. Go to Integrations → Personal Access Tokens\n"
            "4. Create a new token and copy it here"
        )
        help_text.setStyleSheet("color: #666;")
        layout.addWidget(help_text)
        
        layout.addStretch()
        self.setLayout(layout)
        
        # Register fields for validation
        self.registerField("token*", self.token_input)
    
    def validatePage(self) -> bool:
        """Validate token input before proceeding."""
        token = self.token_input.text().strip()
        
        if not token:
            QMessageBox.warning(self, "Error", "Please enter a token")
            return False
        
        if len(token) < 20:
            QMessageBox.warning(self, "Error", "Token appears to be invalid (too short)")
            return False
        
        return True


class VerificationPage(QWizardPage):
    """Token verification page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Verifying Token...")
        self.setSubTitle("Please wait while we validate your API token.")
        
        layout = QVBoxLayout()
        
        self.status_label = QLabel("Verifying token...")
        layout.addWidget(self.status_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(0)  # Indeterminate progress
        layout.addWidget(self.progress_bar)
        
        layout.addStretch()
        self.setLayout(layout)
        
        self.verification_complete = False
        self.verification_success = False
    
    def initializePage(self) -> None:
        """Initialize the page (called when entering)."""
        token = self.wizard().field("token")
        
        if not token:
            self.status_label.setText("No token provided")
            return
        
        # Verify token in background
        QTimer.singleShot(500, lambda: self.verify_token(token))
    
    def verify_token(self, token: str) -> None:
        """
        Verify the provided token.
        
        Args:
            token: API token to verify
        """
        try:
            client = HubstaffAPIClient(token)
            
            # Validate token
            if not client.validate_token():
                self.status_label.setText("❌ Token validation failed. Please check your token.")
                self.verification_success = False
                self.verification_complete = True
                return
            
            # Get user info
            user_info = client.get_me()
            if not user_info:
                self.status_label.setText("❌ Failed to retrieve user information.")
                self.verification_success = False
                self.verification_complete = True
                return
            
            # Save token
            AppSettings.set_api_token(token)
            
            # Extract and save user info
            user_data = user_info.get('user', {})
            user_name = user_data.get('name', 'User')
            user_id = user_data.get('id')
            
            AppSettings.set_user_name(user_name)
            AppSettings.set_user_id(user_id)
            
            self.status_label.setText(f"✅ Successfully authenticated as {user_name}")
            self.verification_success = True
            self.verification_complete = True
            
            logger.info(f"Token verified for user: {user_name}")
        
        except Exception as e:
            logger.error(f"Token verification failed: {e}")
            self.status_label.setText(f"❌ Error: {str(e)}")
            self.verification_success = False
            self.verification_complete = True
    
    def validatePage(self) -> bool:
        """Validate before proceeding to next page."""
        return self.verification_success and self.verification_complete
    
    def isComplete(self) -> bool:
        """Check if page is complete."""
        return self.verification_complete


class CompletionPage(QWizardPage):
    """Completion page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Setup Complete")
        self.setSubTitle("You're all set!")
        
        layout = QVBoxLayout()
        
        success_text = QLabel(
            "✅ Your Hubstaff Guardian is now configured and ready to use.\n"
            "\n"
            "The application will:\n"
            "• Start automatically with Windows\n"
            "• Monitor your Hubstaff tracking status\n"
            "• Alert you if tracking stops unexpectedly\n"
            "• Run quietly in the system tray\n"
            "\n"
            "Click 'Finish' to start monitoring!"
        )
        success_text.setWordWrap(True)
        layout.addWidget(success_text)
        
        self.auto_start_check = QCheckBox("Start application with Windows")
        self.auto_start_check.setChecked(True)
        layout.addWidget(self.auto_start_check)
        
        layout.addStretch()
        self.setLayout(layout)
