@echo off

REM Check for administrative privileges
>nul 2>&1 "%SYSTEMROOT%\system32\cacls.exe" "%SYSTEMROOT%\system32\config\system"
if '%errorlevel%' NEQ '0' (
    echo Requesting administrative privileges...
    powershell -Command "Start-Process -FilePath '%~dpnx0' -Verb RunAs"
    exit /b
)

REM Change directory to the script's location to ensure the .exe is found
cd /d "%~dp0"

REM Launch the executable
echo Launching the application...
if exist "dist\Windows Settings Changer.exe" (
    "dist\Windows Settings Changer.exe"
) else (
    echo ERROR: "dist\Windows Settings Changer.exe" not found.
    echo Please run the build.bat script first to create the executable.
    pause
)
