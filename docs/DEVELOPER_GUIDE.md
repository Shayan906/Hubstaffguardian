# Developer Guide

Guide for developers and contributors to Hubstaff Guardian.

## Project Architecture

### Directory Structure

```
HubstaffGuardian/
├── src/
│   ├── __init__.py
│   ├── api/                 # Hubstaff API client
│   ├── alerts/              # Alert system
│   ├── config/              # Configuration & constants
│   ├── core/                # Core business logic
│   ├── database/            # SQLite database layer
│   ├── monitoring/          # Main monitoring engine
│   ├── ui/                  # PyQt6 UI components
│   └── utils/               # Utility functions
├── build/                   # Build output
├── docs/                    # Documentation
├── installer/               # Inno Setup installer script
├── resources/               # Icons and assets
├── main.py                  # Application entry point
├── main.pyw                 # GUI entry point (no console)
├── build_spec.spec         # PyInstaller specification
├── requirements.txt         # Python dependencies
├── README.md               # Project README
└── LICENSE                 # MIT License
```

## Code Organization

### Module Responsibilities

#### `src/api`
- Hubstaff API communication
- Token validation
- Status retrieval
- Retry logic with backoff

#### `src/monitoring`
- Main monitoring loop
- Status change detection
- Gap detection and validation
- Alert trigger logic

#### `src/alerts`
- Alert level management
- Sound playback
- Alert state tracking
- Gap duration calculation

#### `src/database`
- SQLite connection management
- Schema initialization
- Event logging
- Statistics tracking

#### `src/ui`
- PyQt6 widgets
- Main window
- Dashboard display
- System tray integration

#### `src/config`
- Constants definition
- Settings management
- Credential storage
- Encryption utilities

#### `src/utils`
- Logging setup
- Time utilities
- Formatting functions
- Performance monitoring

## Development Workflow

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/yourusername/hubstaff-guardian.git
cd HubstaffGuardian

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development tools
pip install pytest pytest-cov pylint black flake8
```

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_api.py
```

### Code Quality

```bash
# Format code with black
black src/

# Check code with flake8
flake8 src/

# Lint with pylint
pylint src/

# Type checking (if using type hints)
mypy src/
```

## Key Components

### Monitoring Engine

The heart of the application. Located in `src/monitoring/__init__.py`.

**Main Loop**:
```python
while is_running:
    if should_run_check():
        status = get_tracking_status()
        update_alert_level(status)
    time.sleep(MAIN_CHECK_INTERVAL)
```

**Key Methods**:
- `check_tracking_status()`: Queries API for current status
- `handle_tracking_stopped()`: Initiates gap detection
- `confirm_tracking_gap()`: Confirms after validation period
- `on_tracking_resumed()`: Resolves gap and clears alerts

### Alert Manager

Handles alert escalation. Located in `src/alerts/__init__.py`.

**Alert Levels**:
1. 2 min - Notification
2. 5 min - Popup + sound
3. 10 min - Center warning
4. 15+ min - Flashing + repeated sound

**Key Methods**:
- `get_alert_level()`: Determine level from gap duration
- `trigger_alert()`: Show alert notification
- `play_sound()`: Play audio alert
- `resolve_gap()`: Clear all alerts

### API Client

Interfaces with Hubstaff. Located in `src/api/__init__.py`.

**Main Methods**:
- `validate_token()`: Verify API token
- `get_timer_status()`: Get current timer state
- `get_me()`: Get user information
- `retry_with_backoff()`: Retry failed requests

## Adding Features

### Example: Add Slack Notifications

1. **Create new module**: `src/integrations/slack.py`

```python
from typing import Optional
from src.utils import setup_logging

logger = setup_logging(__name__)

class SlackNotifier:
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    def send_alert(self, alert_level: int, message: str):
        # Send to Slack
        pass
```

2. **Register in alert manager**:

```python
# In src/alerts/__init__.py
from src.integrations.slack import SlackNotifier

self.slack = SlackNotifier(webhook_url)
self.slack.send_alert(alert_level, message)
```

3. **Add to settings UI**:

```python
# In src/ui/__init__.py
slack_webhook = QLineEdit()
save_slack_settings_button.clicked.connect(self.save_slack_url)
```

### Example: Add Database Export

1. **Create export method** in `src/database/__init__.py`:

```python
@staticmethod
def export_to_csv(date: str, filepath: str) -> None:
    """Export daily statistics to CSV."""
    conn = DatabaseConnection.get_connection()
    cursor = conn.cursor()
    
    # Query data
    cursor.execute(
        "SELECT * FROM daily_statistics WHERE statistics_date = ?",
        (date,)
    )
    rows = cursor.fetchall()
    
    # Write to CSV
    import csv
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(rows)
```

2. **Add UI button** to statistics tab

3. **Test export functionality**

## Testing

### Unit Tests

```python
# tests/test_api.py
import pytest
from src.api import HubstaffAPIClient

def test_validate_token():
    client = HubstaffAPIClient("test_token")
    assert client.validate_token() == True

def test_invalid_token():
    client = HubstaffAPIClient("invalid")
    assert client.validate_token() == False
```

### Integration Tests

Test API client with real Hubstaff API (use test account):

```python
# tests/test_integration.py
def test_get_user_info():
    client = HubstaffAPIClient(os.getenv("TEST_TOKEN"))
    user = client.get_me()
    assert user is not None
    assert "user" in user
```

### UI Tests

Test UI components with Qt test framework:

```python
# tests/test_ui.py
from PyQt6.QtWidgets import QApplication
from src.ui import MainWindow

def test_main_window_opens():
    app = QApplication([])
    window = MainWindow()
    assert window.isVisible()
```

## Debugging

### Enable Debug Logging

Set log level in `src/config/constants.py`:

```python
LOG_LEVEL = "DEBUG"  # Instead of "INFO"
```

### View Logs

```
C:\Users\[Username]\AppData\Roaming\HubstaffGuardian\logs\hubstaff_guardian.log
```

### Debug API Calls

Add this to `src/api/__init__.py`:

```python
import json
logger.debug(f"API Response: {json.dumps(response.json(), indent=2)}")
```

### Profile Performance

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# ... code to profile ...

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)
```

## Code Style Guidelines

### Naming Conventions

- **Classes**: `PascalCase` (e.g., `MonitoringEngine`)
- **Functions/Methods**: `snake_case` (e.g., `check_tracking_status`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `MAIN_CHECK_INTERVAL`)
- **Private**: Prefix with `_` (e.g., `_internal_method`)

### Docstrings

```python
def update_alert_level(self, new_level: AlertLevel, session_id: int) -> bool:
    """
    Update alert level and handle level changes.
    
    Args:
        new_level: New alert level
        session_id: Session ID for database logging
    
    Returns:
        True if level changed, False otherwise
    
    Raises:
        ValueError: If session_id is invalid
    """
```

### Type Hints

```python
from typing import Optional, List, Dict, Any, Callable

def get_events(
    session_id: int,
    event_type: str = "all"
) -> Optional[List[Dict[str, Any]]]:
    pass
```

## Continuous Integration

### GitHub Actions Workflow

`.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: windows-latest
    strategy:
      matrix:
        python-version: [3.11]
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: ${{ matrix.python-version }}
      - run: pip install -r requirements.txt pytest
      - run: pytest tests/
```

## Performance Considerations

### CPU Usage
- Monitoring loop uses `time.sleep()` - efficient
- API calls cached for 5 minutes
- Database queries indexed

### Memory Usage
- Keep alert list pruned (30-day retention)
- Don't load entire database into memory
- Use generators for large data sets

### Battery Impact
- 30-second check interval is reasonable
- Avoid busy-waiting loops
- Minimize UI refresh rate

## Security Considerations

### Token Management
- Never log full tokens
- Use `sanitize_log_message()` for all logging
- Store only in Windows Credential Manager

### Database Security
- Encrypt sensitive fields
- Use parameterized queries to prevent SQL injection
- Regular backups of local database

### Credential Handling
- Never hardcode secrets
- Use environment variables for testing
- Clear credentials from memory after use

## Contributing

### Pull Request Process

1. Fork the repository
2. Create feature branch: `git checkout -b feature/my-feature`
3. Make changes and write tests
4. Run linters: `flake8 src/ && black src/`
5. Run tests: `pytest tests/`
6. Commit: `git commit -am 'Add feature'`
7. Push: `git push origin feature/my-feature`
8. Create Pull Request on GitHub

### Code Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No hardcoded secrets
- [ ] Performance impact assessed
- [ ] Security considerations reviewed

## Releases

### Version Numbering

Using Semantic Versioning:
- `MAJOR.MINOR.PATCH` (e.g., 1.0.0)
- MAJOR: Breaking changes
- MINOR: New features
- PATCH: Bug fixes

### Release Process

1. Update version in `src/config/constants.py`
2. Update `CHANGELOG.md`
3. Tag release: `git tag v1.0.0`
4. Build executable and installer
5. Create GitHub release with binaries
6. Announce on relevant channels

## Resources

- [PyQt6 Documentation](https://www.riverbankcomputing.com/software/pyqt/)
- [Hubstaff API Docs](https://api.hubstaff.com/)
- [Python Requests Library](https://requests.readthedocs.io/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

---

**Questions? Open an issue or discussion on GitHub!**
