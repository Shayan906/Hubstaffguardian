# Quick Start Guide

Get Hubstaff Guardian running in 5 minutes.

## Prerequisites

- Windows 10 or 11
- Internet connection
- Hubstaff account with Personal Access Token

## Installation (Recommended)

### Step 1: Download Installer

Go to [GitHub Releases](https://github.com/yourusername/hubstaff-guardian/releases) and download:
- `HubstaffGuardianSetup.exe`

### Step 2: Run Installer

1. Double-click `HubstaffGuardianSetup.exe`
2. Click "Next" through the welcome screen
3. Choose installation location (default is fine)
4. Click "Install"

### Step 3: Setup Wizard

1. **Welcome Page**: Read the introduction, click "Next"
2. **Token Input**: 
   - Go to Hubstaff.com → Account Settings → Integrations → Personal Access Tokens
   - Create a new token
   - Paste the token into the application
   - Click "Next"
3. **Verification**: Wait for token validation (5-10 seconds)
4. **Completion**: Click "Finish"

### Step 4: Done!

The application is now running. You'll see:
- System tray icon (green = tracking active)
- Main dashboard window
- Monitoring status displayed

---

## Building from Source

### Option 1: Quick Build (Automated)

```bash
# Navigate to project directory
cd HubstaffGuardian

# Run build script (Windows)
build_all.bat
```

This will:
1. Create virtual environment
2. Install dependencies
3. Build executable
4. Build installer
5. Output to `installer\output\HubstaffGuardianSetup.exe`

### Option 2: Manual Build

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install pyinstaller

# Build executable
pyinstaller build_spec.spec

# Build installer (requires Inno Setup)
"C:\Program Files (x86)\Inno Setup\iscc.exe" installer\HubstaffGuardian.iss
```

---

## First Time Usage

### Dashboard Overview

The dashboard shows:
- **Tracking Status**: Green (active), Yellow (paused), Red (offline)
- **Current Time**: Pakistan Standard Time (PKT)
- **Monitoring Status**: Active/Paused
- **Alert Level**: Current alert status
- **Gap Duration**: Time since tracking stopped

### Key Controls

- **Pause Monitoring**: Temporarily disable alerts (e.g., lunch break)
- **Resume Monitoring**: Turn monitoring back on
- **System Tray**: Right-click for quick access
- **Minimize**: Hides to tray without closing

### Monitoring Schedule

Automatically monitors:
- **Days**: Sunday through Friday
- **Hours**: 12:00 PM to 8:00 PM (PKT)

Outside these times, monitoring is automatically paused.

---

## Test the Application

### Test Alert Notification

1. Open Hubstaff desktop app
2. Start a timer (start tracking)
3. Wait for Guardian's first check (30 seconds)
4. Stop the Hubstaff timer
5. After 2 minutes, you'll see an alert
6. After 5 minutes, alert sound will play
7. Restart the timer in Hubstaff
8. Alert should close automatically

### Monitor the System Tray

- **Green icon**: Tracking is active (good!)
- **Yellow icon**: Tracking is paused (need to resume)
- **Red icon**: Hubstaff offline (check internet)

---

## Configuration

### Basic Settings

Located in: `%APPDATA%\HubstaffGuardian\`

**Never manually edit**:
- `data/hubstaff_guardian.db` (database)
- `logs/hubstaff_guardian.log` (log file)

### Change Token

1. Open application dashboard
2. Go to "Settings" tab
3. Click "Re-authenticate"
4. Follow the setup wizard again

---

## Troubleshooting

### "Token validation failed"

**Check:**
1. Token is copied exactly (no spaces)
2. Internet connection is working
3. Hubstaff account is active
4. Token hasn't expired (older than 6 months)

**Fix:**
1. Go to Hubstaff account settings
2. Delete the old token
3. Create a new one
4. Re-authenticate in Guardian

### No alerts showing

**Check:**
1. Current time is between 12 PM - 8 PM PKT
2. Current day is Sunday - Friday
3. Monitoring is not paused (button should say "Pause Monitoring")
4. Hubstaff is actually running

**Fix:**
1. Check the monitoring schedule
2. Click "Resume Monitoring" if paused
3. Verify Hubstaff app is installed

### Application won't start

1. Right-click `HubstaffGuardian.exe` → "Run as Administrator"
2. Check Windows Firewall isn't blocking it
3. Reinstall from scratch:
   - Uninstall application
   - Delete `%APPDATA%\HubstaffGuardian\`
   - Reinstall fresh

---

## Performance

Guardian should use:
- **CPU**: < 1% when idle
- **Memory**: ~100-150 MB
- **Disk**: ~20 MB (application) + database size

If usage exceeds these, restart the application.

---

## Support

### Getting Help

1. Check the [Full User Manual](USER_MANUAL.md)
2. Review [FAQ](https://github.com/yourusername/hubstaff-guardian/wiki/FAQ)
3. [Report an issue](https://github.com/yourusername/hubstaff-guardian/issues)

### Logs Location

```
C:\Users\[YourUsername]\AppData\Roaming\HubstaffGuardian\logs\
```

Include logs when reporting issues.

---

## Next Steps

1. ✅ Install Guardian
2. ✅ Enter your API token
3. ✅ Let it run - it monitors automatically
4. 📖 Read [User Manual](USER_MANUAL.md) for advanced features
5. 💬 Join the [community discussions](https://github.com/yourusername/hubstaff-guardian/discussions)

---

**You're all set! Guardian will ensure your tracking is never accidentally stopped.** ✅
