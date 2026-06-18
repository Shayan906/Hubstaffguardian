# User Manual

Complete user guide for Hubstaff Guardian.

## Getting Started

### First Launch

When you launch Hubstaff Guardian for the first time, you'll see the setup wizard.

#### Step 1: Welcome
- Read the introduction
- Understand what Hubstaff Guardian does
- Click "Next >"

#### Step 2: Enter API Token
1. Log in to Hubstaff.com
2. Go to Account Settings → Integrations → Personal Access Tokens
3. Create a new token
4. Copy the token
5. Paste it into the "Personal Access Token" field
6. Click "Next >"

#### Step 3: Verify Token
- The application will validate your token
- You'll see a confirmation message with your name
- Click "Next >" to proceed

#### Step 4: Completion
- Choose "Start application with Windows" if desired
- Click "Finish" to complete setup
- The main dashboard appears

---

## Main Dashboard

### Status Indicators

#### 🟢 Green (Tracking Active)
- Hubstaff timer is running
- No alert is needed
- Everything is normal

#### 🟡 Yellow (Tracking Stopped)
- Hubstaff is open but timer is not running
- If this persists, alerts will trigger

#### 🔴 Red (Hubstaff Offline)
- Cannot connect to Hubstaff servers
- Check your internet connection
- Alerts may trigger if offline too long

#### ⚪ Gray (Unknown)
- Status cannot be determined
- Usually means the app just started
- Wait a few seconds for status to update

### Dashboard Sections

**Tracking Status**
- Current state of Hubstaff tracking
- Updates every 30 seconds

**Current Time**
- Shows current time in Pakistan Standard Time (PKT)
- Used to determine monitoring window

**Monitoring Status**
- Shows if monitoring is active
- Tells you if the application is working

**Alert Level**
- Current alert escalation level (None, 1-4)
- Indicates urgency of situation

**Current Gap Duration**
- Time since tracking stopped
- Resets to 0 when tracking resumes

---

## Monitoring Schedule

### Monitoring Window

Hubstaff Guardian only monitors during:

- **Days**: Sunday through Friday
- **Time**: 12:00 PM to 8:00 PM (Pakistan Standard Time)

### Outside Monitoring Hours

- Saturday is skipped
- Before 12:00 PM PKT: No monitoring
- After 8:00 PM PKT: No monitoring
- Paused monitoring shows in the app

### Manual Override

You can manually pause/resume monitoring:

1. Click the "Pause Monitoring" button
2. Button changes to "Resume Monitoring"
3. Click again to resume

---

## Alert System

### Alert Levels

#### Level 1: 2 Minutes
- **Trigger**: Tracking inactive for 2 minutes
- **Alert**: Desktop notification
- **Action**: None yet, just informing you

#### Level 2: 5 Minutes
- **Trigger**: Tracking inactive for 5 minutes
- **Alert**: Popup window + warning sound
- **Action**: Start tracking now

#### Level 3: 10 Minutes
- **Trigger**: Tracking inactive for 10 minutes
- **Alert**: Large center-screen warning
- **Action**: Start tracking immediately

#### Level 4: 15+ Minutes
- **Trigger**: Tracking inactive for 15+ minutes
- **Alert**: Always-on-top flashing window
- **Sound**: Repeating alert every 60 seconds
- **Action**: CRITICAL - Start tracking NOW

### Alert Behavior

**Dismissing Alerts**
- Alerts automatically close when tracking resumes
- Can also click to dismiss (but tracking is still off)

**Alert Sounds**
- Mute in Windows volume mixer if needed
- To disable permanently, modify settings file

**Multiple Alerts**
- Only one alert window shows at a time
- Level changes upgrade to new alert

---

## Pausing Monitoring

### Why Pause?

- Lunch breaks
- Meetings (non-billable)
- Time off during work hours
- System maintenance

### How to Pause

1. Click "Pause Monitoring" button on dashboard
2. Button changes to "Resume Monitoring"
3. Status shows "Paused"
4. No alerts will trigger while paused

### How to Resume

1. Click "Resume Monitoring" button
2. Monitoring resumes immediately

---

## System Tray

Hubstaff Guardian runs in your system tray (taskbar notification area).

### Tray Icon Colors

- 🟢 Green: Tracking active
- 🟡 Yellow: Tracking paused
- 🔴 Red: Hubstaff offline
- ⚪ Gray: Unknown status

### Tray Menu

**Right-click the tray icon:**

- **Show**: Open the dashboard window
- **Pause Monitoring**: Toggle pause
- **Exit**: Close the application

### Minimizing

- Click minimize button = hides to tray (doesn't close)
- Click tray icon = shows dashboard again
- Close button = quits application

---

## Settings

Located in the Settings tab on the dashboard.

### Available Settings

- Token management (re-authenticate)
- Monitoring window times (if customizing)
- Alert preferences
- Auto-start on Windows

---

## Troubleshooting

### Problem: No Alerts Appearing

**Check 1**: Is monitoring paused?
- Button should say "Pause Monitoring" (not "Resume")

**Check 2**: Is the time within monitoring window?
- Between 12 PM - 8 PM PKT?
- Sunday through Friday?

**Check 3**: Are alert sounds muted?
- Check Windows volume mixer
- Unmute Hubstaff Guardian

**Check 4**: Is Hubstaff actually running?
- Application only alerts if Hubstaff is installed
- Make sure Hubstaff is closed to test

### Problem: "Token Validation Failed"

**Solution 1**: Verify token
- Check token is correct (no extra spaces)
- Log into Hubstaff to ensure account is active
- Check internet connection

**Solution 2**: Regenerate token
- Go to Hubstaff Account Settings
- Delete the old token
- Create a new one
- Enter new token in Guardian settings

**Solution 3**: Restart the app
- Exit Hubstaff Guardian
- Wait 10 seconds
- Reopen Hubstaff Guardian

### Problem: High CPU Usage

**This is abnormal.** Try:

1. Restart Hubstaff Guardian
2. Check for Windows updates
3. Restart your computer
4. Report on GitHub with logs

### Problem: Application Crashes

1. Check Windows Event Viewer for errors
2. Restart the application
3. Check if another instance is running
4. Reinstall the application
5. Report the issue with error logs

### Problem: Not Starting with Windows

1. Reinstall the application
2. During setup, select "Start with Windows"
3. Manually add to Task Scheduler if needed

---

## Best Practices

### For Accurate Tracking

1. **Start Tracking Immediately**
   - Start Hubstaff timer when you start work
   - Don't rely solely on alerts

2. **Use Proper Time Tracking**
   - Always pause Hubstaff when not working
   - Don't let it run overnight

3. **Check Status Regularly**
   - Glance at the tray icon occasionally
   - Ensures no gaps have occurred

4. **Report Gaps**
   - If large gaps occur, adjust Hubstaff clock manually
   - Contact manager if significant time is missing

### Security

1. **Never Share Your Token**
   - Keep your Personal Access Token secret
   - Don't give it to anyone

2. **Secure Your Computer**
   - Your token is stored locally
   - Ensure your Windows password is strong

3. **Log Out When Away**
   - Lock your computer when leaving desk
   - Prevents unauthorized access to app

---

## Statistics and Reports

Hubstaff Guardian tracks:

- Total time monitoring
- Total time tracked
- Tracking gaps
- Alert history
- Recovery events

### Accessing Reports

1. Go to "Statistics" tab
2. View daily summary
3. Export to CSV for external analysis

---

## Frequently Asked Questions

**Q: Does Hubstaff Guardian upload my data?**
A: No. All data is stored locally on your computer.

**Q: Can I run multiple instances?**
A: Not recommended. Only one instance should run at a time.

**Q: Does it work with multiple monitors?**
A: Yes, alerts appear on your primary monitor.

**Q: What if I close the main window?**
A: App continues running in system tray. You can reopen it from the tray menu.

**Q: Can I disable alerts?**
A: Yes, alerts will not trigger outside monitoring hours. You can also pause monitoring.

**Q: What if Hubstaff is not installed?**
A: Guardian uses the Hubstaff API, not process detection. Hubstaff just needs your account active.

---

## Support

- 📖 [Full Documentation](https://github.com/yourusername/hubstaff-guardian/wiki)
- 🐛 [Report Issues](https://github.com/yourusername/hubstaff-guardian/issues)
- 💬 [Discussions & Help](https://github.com/yourusername/hubstaff-guardian/discussions)

---

## Version Information

- **Current Version**: 1.0.0
- **Last Updated**: 2025
- **Platform**: Windows 10/11 64-bit

---

**Thank you for using Hubstaff Guardian! Never miss tracked work time again.** ⏱️
