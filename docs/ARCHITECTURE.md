# Architecture Overview

High-level architecture and design of Hubstaff Guardian.

## System Architecture

```
┌─────────────────────────────────────────────────────┐
│                 Windows Operating System             │
│  (Task Scheduler, Credential Manager, Notifications)│
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼──────────┐   ┌─────────▼─────────┐
│  Main Application │   │  System Tray      │
│   (PyQt6 GUI)    │   │    Integration    │
└───────┬──────────┘   └─────────┬─────────┘
        │                        │
        │      ┌─────────────────┤
        │      │                 │
        │      ▼                 ▼
┌───────┴──────────────────────────────┐
│      Monitoring Engine (Core)         │
│  - Status checking                    │
│  - Gap detection                      │
│  - Alert management                   │
└───────┬────────────┬──────────────────┘
        │            │
        ▼            ▼
┌──────────────┐  ┌────────────────┐
│ Hubstaff API │  │    Local       │
│   Client     │  │   Database     │
│              │  │   (SQLite)     │
└──────────────┘  └────────────────┘
        │
        ▼
┌──────────────────┐
│  Hubstaff Server │
│  (hubstaff.com)  │
└──────────────────┘
```

## Component Responsibilities

### 1. Monitoring Engine (`src/monitoring/`)

**Purpose**: Core business logic for tracking status monitoring

**Key Responsibilities**:
- Periodic polling of Hubstaff API
- Tracking status analysis
- Gap detection and validation
- Alert escalation decision
- Event logging

**Key Methods**:
- `_monitoring_loop()`: Main loop running every 30 seconds
- `_check_tracking_status()`: Query API for current status
- `_handle_tracking_stopped()`: Process when tracking stops
- `_confirm_tracking_gap()`: Confirm gap after validation delay

### 2. Hubstaff API Client (`src/api/`)

**Purpose**: Interface with Hubstaff API

**Key Responsibilities**:
- Token validation
- User information retrieval
- Timer status querying
- Retry logic with exponential backoff
- Response caching

**Key Methods**:
- `validate_token()`: Verify API token
- `get_tracking_status()`: Get current timer state
- `get_timer_status()`: Get detailed timer info
- `retry_with_backoff()`: Automatic retries

### 3. Alert Manager (`src/alerts/`)

**Purpose**: Alert escalation and notification

**Key Responsibilities**:
- Alert level calculation
- Sound playback management
- Alert state tracking
- Recovery event handling
- Callback notifications

**Alert Levels**:
```
2 min  → Level 1: Desktop notification
5 min  → Level 2: Popup + sound
10 min → Level 3: Center warning
15+ min → Level 4: Flashing + repeated sound
```

### 4. Database Layer (`src/database/`)

**Purpose**: Data persistence

**Stores**:
- Monitoring sessions
- Tracking events
- Tracking gaps
- Alert history
- Daily statistics
- API status

**Key Methods**:
- `create_or_get_session()`: Session management
- `log_tracking_event()`: Event recording
- `record_tracking_gap()`: Gap tracking
- `log_alert()`: Alert history

### 5. UI Components (`src/ui/`)

**Purpose**: User interface and interaction

**Components**:
- Main dashboard window
- Status indicators
- System tray integration
- Onboarding wizard
- Settings dialog

**Key Widgets**:
- `StatusIndicator`: Visual status display
- `MainWindow`: Main application window
- `OnboardingWizard`: Setup wizard

### 6. Configuration (`src/config/`)

**Purpose**: Settings and constants

**Provides**:
- Application constants
- Settings management
- Credential storage (Windows Credential Manager)
- Encryption utilities

### 7. Utilities (`src/utils/`)

**Purpose**: Common utilities

**Provides**:
- Logging setup
- Time/timezone utilities
- String formatting
- Performance monitoring

## Data Flow

### 1. Normal Operation

```
Timer: Every 30 seconds
    ↓
Check Hubstaff API Status
    ↓
Status = Active/Stopped/Offline?
    ↓
├─ Active: Clear any gaps
├─ Stopped: Start validation timer
└─ Offline: Notify user

If tracking stopped for validation period:
    ↓
Confirm gap + Start alerts
    ↓
Escalate alerts every N minutes:
    ├─ 2 min: Notification
    ├─ 5 min: Popup + sound
    ├─ 10 min: Warning
    └─ 15+ min: Flashing + sound

When tracking resumes:
    ↓
Resolve gap + Clear alerts
```

### 2. Alert Escalation

```
Tracking Stops
    ↓
0-2 min: No action
    ↓
2 min threshold
    ├─ Log event to database
    └─ Notify callbacks (UI, logging)
    ↓
5 min threshold
    ├─ Level 1 → Level 2
    └─ Play sound
    ↓
10 min threshold
    ├─ Level 2 → Level 3
    └─ Show warning
    ↓
15 min threshold
    ├─ Level 3 → Level 4
    ├─ Flash window
    └─ Repeat sound every 60s
```

## Threading Model

### Main Thread
- PyQt6 event loop
- User interface updates
- Signal handling

### Monitoring Thread
- `MonitoringEngine._monitoring_loop()`
- Runs continuously in background
- Makes API calls
- Thread-safe database access

### Sound Playback Thread
- Spawned when sound needed
- Plays alert tones
- Can be stopped cleanly

```
Main Thread              Monitoring Thread        Sound Thread
    │                          │                       │
    ├─ UI Events               │                       │
    ├─ Timer (1s)              │                       │
    │   │                       │                       │
    │   └─► Update Dashboard    │                       │
    │                           │                       │
    │                    Every 30s                      │
    │                    Check API                      │
    │                           │                       │
    │◄──────────────────────────┤                       │
    │   (Status Update Signal)  │                       │
    │                           │                       │
    │                    Alert needed?                  │
    │                           │                       │
    │◄──────────────────────────┼──────────────────────►│
    │  (Play sound callback)    │      Play Sound       │
    │                           │                       │
```

## State Machine

### Monitoring Engine States

```
INITIALIZING
    ↓
RUNNING ←→ PAUSED
    ↓
ERROR
    ↓
STOPPED
```

### Tracking Status States

```
UNKNOWN
    ↓
├─ ACTIVE (good!)
├─ STOPPED (starts gap detection)
├─ OFFLINE (connection lost)
└─ NO_INTERNET (no connectivity)
```

## Error Handling Strategy

### API Errors

```
API Call Fails
    ↓
Increment failure counter
    ↓
Retry with exponential backoff (1s, 2s, 4s)
    ↓
All retries failed?
    ├─ YES: Return OFFLINE status
    └─ NO: Retry succeeded, reset counter
```

### Database Errors

```
Database Operation Fails
    ↓
Log error with context
    ↓
Return default/None value
    ↓
Continue operation with degraded function
    ↓
Retry on next cycle
```

### UI Errors

```
UI Update Fails
    ↓
Catch exception
    ↓
Log error
    ↓
Display fallback UI
    ↓
Continue without crashing
```

## Performance Considerations

### CPU Usage
- **Idle**: < 1% (sleeping in timers)
- **Check cycle**: 0.1-0.5% (brief API call)
- **Overall**: Should average < 1%

### Memory Usage
- **Baseline**: ~60 MB (Python runtime)
- **Application**: ~30-40 MB (UI + logic)
- **Database**: Variable (historical data)
- **Target**: < 150 MB total

### Network Usage
- **API Calls**: ~500 bytes per request
- **Frequency**: Every 30 seconds
- **Monthly**: ~36 MB (minimal impact)

### Startup Time
- Target: < 2 seconds from launch to first check

## Extensibility

### Plugin Architecture (Future)

The system is designed to support future modules:

```
src/integrations/
├── slack/          # Slack notifications
├── teams/          # Microsoft Teams alerts
├── telegram/       # Telegram bot
└── email/          # Email reports
```

Each module would:
1. Implement standard interface
2. Register with alert manager
3. Receive callbacks on events
4. Handle own configuration

### Database Extension

New event types can be added without schema changes:
- Use `details` JSON field
- Add new tables for complex data
- Maintain migration scripts

## Security Architecture

### Credential Storage

```
User Input (Token)
    ↓
Validate format
    ↓
Try Windows Credential Manager
    ├─ Success: Stored securely (Windows encrypts)
    └─ Fallback: Encrypt with machine key
    ↓
Retrieve only when needed
    ↓
Pass to API client
    ↓
Never log or display
```

### Sensitive Data Handling

```
API Response
    ↓
Sanitize before logging
    ├─ Replace tokens with [REDACTED]
    ├─ Remove auth headers
    └─ Remove secret values
    ↓
Store only necessary data
    ↓
Encrypt at rest (if needed)
```

## Deployment Architecture

### Installation

```
User runs HubstaffGuardianSetup.exe
    ↓
Inno Setup installer
    ├─ Create: %ProgramFiles%\Hubstaff Guardian\
    ├─ Create: Desktop shortcut
    ├─ Create: Start Menu shortcut
    └─ Add: Startup registry entry
    ↓
Launch application
    ↓
First run: Show onboarding wizard
    ↓
Token validated
    ↓
Application runs normally
```

### Updates

Future update mechanism:
1. Check GitHub releases
2. Compare versions
3. Download new installer
4. Run in-place upgrade
5. Preserve settings and database

---

**This architecture ensures reliability, maintainability, and extensibility while prioritizing security and performance.**
