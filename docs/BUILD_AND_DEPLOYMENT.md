# Build and Deployment Guide

Complete guide for building Hubstaff Guardian from source and creating distribution packages.

## Table of Contents

1. [Development Setup](#development-setup)
2. [Building the Executable](#building-the-executable)
3. [Creating the Installer](#creating-the-installer)
4. [Deployment](#deployment)
5. [Troubleshooting](#troubleshooting)

---

## Development Setup

### System Requirements

- Windows 10/11 (64-bit)
- Python 3.11 or later
- Git
- Administrator access to command prompt

### Step 1: Install Python

1. Download Python 3.11+ from [python.org](https://www.python.org/downloads/)
2. Run the installer
3. **Important**: Check "Add Python to PATH"
4. Click "Install Now"

### Step 2: Clone Repository

```bash
git clone https://github.com/yourusername/hubstaff-guardian.git
cd HubstaffGuardian
```

### Step 3: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Verify activation (you should see "(venv)" in your prompt)
```

### Step 4: Install Dependencies

```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install project dependencies
pip install -r requirements.txt

# Install build tools
pip install pyinstaller
```

### Step 5: Verify Installation

```bash
# Test the application runs
python main.py
```

---

## Building the Executable

### Step 1: Prepare Build Directory

```bash
# Ensure virtual environment is activated
venv\Scripts\activate

# Navigate to project directory
cd HubstaffGuardian

# Clean old builds
rmdir /s /q build dist
```

### Step 2: Build Executable with PyInstaller

```bash
# Build using the spec file
pyinstaller build_spec.spec

# Alternative: Build with custom options
pyinstaller ^
  --onefile ^
  --windowed ^
  --icon=resources\icon.ico ^
  --add-data "resources:resources" ^
  --name HubstaffGuardian ^
  main.py
```

**Options Explained**:
- `--onefile`: Creates single executable file instead of folder
- `--windowed`: No console window (GUI mode)
- `--icon`: Sets application icon
- `--add-data`: Includes additional files
- `--name`: Executable name

### Step 3: Verify Build

```bash
# Test the executable
dist\HubstaffGuardian\HubstaffGuardian.exe

# Or if using --onefile
dist\HubstaffGuardian.exe
```

### Build Output

- **Location**: `dist\` folder
- **Files**: `HubstaffGuardian.exe` and supporting libraries
- **Size**: ~150-200 MB

---

## Creating the Installer

### Prerequisites

1. **Download Inno Setup**: [jrsoftware.org](https://jrsoftware.org/isdl.php)
2. **Install Inno Setup**: Run the installer, default options are fine
3. **Verify installation**: Check that `iscc.exe` is in `C:\Program Files (x86)\Inno Setup\`

### Step 1: Prepare Installer Files

```bash
# Copy built executable to build directory
mkdir build\HubstaffGuardian
copy dist\HubstaffGuardian\* build\HubstaffGuardian\

# Copy additional files
copy README.md build\HubstaffGuardian\
copy LICENSE build\HubstaffGuardian\
xcopy /E docs build\HubstaffGuardian\docs\
```

### Step 2: Compile Installer

**Method 1: Using Inno Setup GUI**

1. Open Inno Setup
2. File → Open → Select `installer\HubstaffGuardian.iss`
3. Click "Compile"
4. Wait for compilation to complete
5. Installer will be in `installer\output\HubstaffGuardianSetup.exe`

**Method 2: Command Line**

```bash
# Ensure Inno Setup is in PATH or use full path
"C:\Program Files (x86)\Inno Setup\iscc.exe" installer\HubstaffGuardian.iss

# Output will be in: installer\output\HubstaffGuardianSetup.exe
```

### Step 3: Verify Installer

```bash
# Test the installer
installer\output\HubstaffGuardianSetup.exe

# Follow the installation wizard
# Verify the application starts correctly after installation
```

---

## Deployment

### Release on GitHub

1. **Create Release**:
   ```bash
   # Tag the release
   git tag v1.0.0
   git push origin v1.0.0
   ```

2. **Upload Files**:
   - Go to GitHub Releases
   - Create new release from tag
   - Upload:
     - `dist\HubstaffGuardian\HubstaffGuardian.exe`
     - `installer\output\HubstaffGuardianSetup.exe`
   - Add release notes

### Distribution Checklist

- [ ] Executable tested on clean Windows machine
- [ ] Installer tested on clean Windows machine
- [ ] No leftover debug files in build
- [ ] Version number updated in `src/config/constants.py`
- [ ] README.md is up to date
- [ ] License file included
- [ ] Release notes written
- [ ] Files digitally signed (optional but recommended)

### Auto-Update Setup (Optional)

1. Setup GitHub releases as update source
2. Configure update checker in `src/core/update_checker.py`
3. Show update notifications to users

---

## Troubleshooting

### PyInstaller Issues

**Problem**: "Error collecting datas"
```bash
# Solution: Ensure paths are correct relative to project root
# Use forward slashes in spec file even on Windows
```

**Problem**: Executable crashes on startup
```bash
# Run with console to see error
pyinstaller --console build_spec.spec

# Check error message and add missing imports to hiddenimports
```

**Problem**: Missing module errors
```bash
# Add to hiddenimports in spec file
hiddenimports=['module.name', 'another.module']

# Rebuild
pyinstaller build_spec.spec
```

### Inno Setup Issues

**Problem**: "Script compilation failed"
```bash
# Check .iss file syntax:
# - Verify all paths exist
# - Use absolute paths for BuildDir
# - Check directory separators (backslashes)
```

**Problem**: Installer won't run
```bash
# Download latest Inno Setup version
# Check Windows antivirus isn't blocking it
# Try running as administrator
```

### Installation Issues

**Problem**: Application won't start after installation
```
# Check Windows Event Viewer for errors
# Reinstall .NET Framework
# Run installer as administrator
```

**Problem**: API token not working
```
# Check internet connection
# Verify token hasn't expired
# Clear stored credentials and re-authenticate
```

---

## Performance Optimization

### Reducing Executable Size

```bash
# Use --onefile for smaller file count
pyinstaller --onefile --windowed main.py

# Use UPX compression (if available)
pyinstaller --upx-dir=C:\upx main.py
```

### Faster Build Times

```bash
# Skip unused modules
pyinstaller --exclude-module=matplotlib main.py

# Use caching
pyinstaller --clean build_spec.spec
```

---

## Signing the Executable (Optional)

For production releases, consider code signing:

```bash
# Requires certificate
signtool sign /f certificate.pfx /p password installer\output\HubstaffGuardianSetup.exe

# Verify signature
signtool verify /pa installer\output\HubstaffGuardianSetup.exe
```

---

## CI/CD Pipeline (GitHub Actions)

Create `.github/workflows/build.yml`:

```yaml
name: Build

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt pyinstaller
      - run: pyinstaller build_spec.spec
      - uses: actions/upload-artifact@v2
        with:
          name: HubstaffGuardian
          path: dist/
```

---

## Support & Issues

- Check [GitHub Issues](https://github.com/yourusername/hubstaff-guardian/issues)
- Review logs in `%APPDATA%\HubstaffGuardian\logs\`
- Attach error logs when reporting issues

---

**For questions or issues, please open an issue on GitHub.**
