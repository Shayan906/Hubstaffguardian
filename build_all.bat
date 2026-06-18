@echo off
REM Complete build script - builds executable and installer
REM Runs both build.bat and build_installer.bat

setlocal enabledelayedexpansion

echo.
echo ==========================================
echo Hubstaff Guardian - Complete Build Process
echo ==========================================
echo.

REM Run executable build
call build.bat
if %errorlevel% neq 0 (
    echo ERROR: Executable build failed
    exit /b 1
)

REM Run installer build
call build_installer.bat
if %errorlevel% neq 0 (
    echo ERROR: Installer build failed
    exit /b 1
)

echo.
echo ==========================================
echo COMPLETE BUILD SUCCESSFUL!
echo ==========================================
echo.
echo Deliverables:
echo - Portable Executable: dist\HubstaffGuardian\HubstaffGuardian.exe
echo - Installer: installer\output\HubstaffGuardianSetup.exe
echo.
echo You can now distribute these files to end users!
echo.

pause
