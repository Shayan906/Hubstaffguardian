@echo off
REM Build installer script for Hubstaff Guardian
REM Requires Inno Setup to be installed

setlocal enabledelayedexpansion

echo.
echo ==========================================
echo Hubstaff Guardian - Installer Build Script
echo ==========================================
echo.

REM Check if executable exists
if not exist "dist\HubstaffGuardian\HubstaffGuardian.exe" (
    echo ERROR: Executable not found. Please run build.bat first
    pause
    exit /b 1
)

REM Prepare build directory
echo Preparing installer files...
if not exist "build" mkdir build
if exist "build\HubstaffGuardian" rmdir /s /q build\HubstaffGuardian
mkdir build\HubstaffGuardian

echo Copying executable and dependencies...
xcopy /E /I "dist\HubstaffGuardian\*" "build\HubstaffGuardian\"

echo Copying documentation...
copy "README.md" "build\HubstaffGuardian\"
copy "LICENSE" "build\HubstaffGuardian\"
if exist "docs" xcopy /E /I "docs\*" "build\HubstaffGuardian\docs\"

REM Check if Inno Setup is installed
set "INNO_PATH=C:\Program Files (x86)\Inno Setup\iscc.exe"
if not exist "%INNO_PATH%" (
    echo.
    echo ERROR: Inno Setup not found at %INNO_PATH%
    echo Please install Inno Setup from: https://jrsoftware.org/isdl.php
    echo.
    pause
    exit /b 1
)

REM Create installer directory
if not exist "installer\output" mkdir installer\output

echo.
echo Compiling installer...
"%INNO_PATH%" installer\HubstaffGuardian.iss

if %errorlevel% neq 0 (
    echo ERROR: Installer compilation failed
    pause
    exit /b 1
)

echo.
echo ==========================================
echo Installer created successfully!
echo ==========================================
echo.
echo Installer location: installer\output\HubstaffGuardianSetup.exe
echo.
echo Next steps:
echo 1. Test the installer:
echo    installer\output\HubstaffGuardianSetup.exe
echo 2. Verify the application works after installation
echo 3. Ready for distribution!
echo.

pause
