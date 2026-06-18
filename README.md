# Hubstaff Guardian - Enterprise-Grade Hubstaff Tracking Monitor

**Never lose tracked work time again.**

Hubstaff Guardian is a professional Windows desktop application that ensures your Hubstaff tracking is always active. It monitors your tracking status in real-time, detects when tracking stops unexpectedly, and alerts you with escalating notifications.

## Features

### 🟢 Real-Time Monitoring
- Continuous monitoring of Hubstaff tracking status
- Uses Hubstaff API as the primary source of truth
- Smart validation to prevent false alerts
- Automatic recovery detection

### 🚨 Intelligent Alert System
- **Level 1** (2 min): Desktop notification
- **Level 2** (5 min): Larger popup + warning sound
- **Level 3** (10 min): Center-screen warning
- **Level 4** (15+ min): Always-on-top flashing alert

### ⏰ Smart Scheduling
- Monitors Sunday to Friday, 12 PM - 8 PM PKT
- Automatic disable outside monitoring hours
- Manual pause/resume controls
- Timezone-aware for Pakistan Standard Time

### 🛡️ Enterprise Security
- API token stored securely in Windows Credential Manager
- End-to-end encrypted sensitive settings
- No plaintext credentials
- Secure logging without exposing tokens

### 📊 Dashboard & Reporting
- Real-time status display
- Daily statistics and tracking reports
- Monitoring history and gap analysis
- Export to CSV/Excel

### 🖥️ System Integration
- Runs silently in system tray
- Starts automatically with Windows
- Minimal CPU and memory usage
- Survives system restarts, sleep cycles, and internet outages

## System Requirements

- Windows 10 or later (64-bit)
- .NET Framework 4.7.2 or later
- 150 MB free disk space
- 2 GB RAM

## Installation

### Option 1: Standalone Installer (Recommended)

1. Download `HubstaffGuardianSetup.exe` from [Releases](https://github.com/yourusername/hubstaff-guardian/releases)
2. Double-click to run the installer
3. Follow the setup wizard
4. Enter your Hubstaff Personal Access Token
5. Done! The application starts automatically

### Option 2: Portable Executable

1. Download `HubstaffGuardian.exe` from [Releases](https://github.com/yourusername/hubstaff-guardian/releases)
2. Run the executable directly
3. No installation required

### Option 3: From Source

```bash
# Clone repository
git clone https://github.com/yourusername/hubstaff-guardian.git
cd HubstaffGuardian

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

## Getting Your API Token

1. Log in to [Hubstaff](https://hubstaff.com)
2. Click on your profile icon (top-right)
3. Go to **Account Settings**
4. Navigate to **Integrations** → **Personal Access Tokens**
5. Click **Create New Token**
6. Give it a name (e.g., "Guardian")
7. Copy the token and paste into the setup wizard

## Usage

### First Launch
- Complete the setup wizard
- Enter your Hubstaff Personal Access Token
- Choose to start with Windows (recommended)

### Dashboard
- **Tracking Status**: Shows current monitoring state (Green/Yellow/Red)
- **Monitoring Status**: Shows if monitoring is active
- **Alert Level**: Current alert escalation level
- **Gap Duration**: Time since tracking stopped (if applicable)

### Controls
- **Pause Monitoring**: Temporarily disable monitoring (e.g., during lunch)
- **System Tray**: Right-click tray icon for menu options
- **Minimize**: Click minimize to hide to tray (doesn't close app)

### Alerts
- Desktop notifications for Level 1-2 alerts
- Pop-up windows for Level 3-4 alerts
- Audio alerts for Level 2+ (can be muted in settings)
- Auto-close when tracking resumes

## Configuration

### Settings File Location
```
C:\Users\[YourUsername]\AppData\Roaming\HubstaffGuardian\config\settings.json
```

### Database Location
```
C:\Users\[YourUsername]\AppData\Roaming\HubstaffGuardian\data\hubstaff_guardian.db
```

### Log Files Location
```
C:\Users\[YourUsername]\AppData\Roaming\HubstaffGuardian\logs\hubstaff_guardian.log
```

## Building from Source

### Prerequisites
- Python 3.11+
- pip
- PyInstaller
- Inno Setup (for installer)

### Build Steps

1. **Install dependencies**
```bash
pip install -r requirements.txt
pip install pyinstaller
```

2. **Build executable**
```bash
pyinstaller build_spec.spec
```

3. **Create installer** (requires Inno Setup)
```bash
iscc installer\HubstaffGuardian.iss
```

The installer will be created in `installer\output\HubstaffGuardianSetup.exe`

## Troubleshooting

### Token Validation Failed
- Ensure token is correct and has not expired
- Verify internet connection
- Check if Hubstaff API is accessible
- Try regenerating the token

### No Alerts Appearing
- Check if monitoring is paused (press Resume)
- Verify alert sounds are not muted in Windows
- Check if current time is within monitoring window
- Review logs for errors

### High CPU Usage
- This is abnormal. Check logs in `AppData\Roaming\HubstaffGuardian\logs\`
- Restart the application
- Report the issue on GitHub

### Application Won't Start
- Delete `AppData\Roaming\HubstaffGuardian\config\settings.json` to reset settings
- Reinstall from scratch
- Check Windows Event Viewer for errors

## Privacy & Security

- **Local Storage**: All data is stored locally on your computer
- **Token Security**: API token is stored in Windows Credential Manager (encrypted)
- **No Cloud Sync**: Your data never leaves your computer
- **Logging**: Logs are sanitized to exclude sensitive information
- **Open Source**: Code is auditable for security concerns

## Architecture

The application uses a modular architecture:

```
src/
├── api/          # Hubstaff API client
├── alerts/       # Alert management system
├── config/       # Configuration and settings
├── database/     # SQLite database layer
├── monitoring/   # Core monitoring engine
├── ui/           # PyQt6 user interface
└── utils/        # Utilities and helpers
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## Support

- 📖 [Documentation](docs/)
- 🐛 [Report Issues](https://github.com/yourusername/hubstaff-guardian/issues)
- 💬 [Discussions](https://github.com/yourusername/hubstaff-guardian/discussions)

## Acknowledgments

- Built with [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) for UI
- Uses [Hubstaff API](https://api.hubstaff.com/) for tracking data
- Inspired by professional SaaS applications

---

**Made with ❤️ for remote workers who never want to miss tracked time again.**
