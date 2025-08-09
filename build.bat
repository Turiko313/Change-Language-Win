@echo off
echo =======================================================
echo Installing/Updating required Python packages...
echo =======================================================
pip install --upgrade ttkbootstrap pyinstaller

echo.
echo =======================================================
echo Building the executable from .spec file...
echo =======================================================
pyinstaller "Windows Settings Changer.spec"

echo.
echo =======================================================
echo Cleaning up build files...
echo =======================================================
REM Move the executable to the root directory
move "dist\Windows Settings Changer.exe" "Windows Settings Changer.exe"

REM Remove temporary directories and files
rmdir /s /q build
rmdir /s /q dist
del "Windows Settings Changer.spec"

echo.
echo =======================================================
echo Build complete. "Windows Settings Changer.exe" is now in the root folder.
echo =======================================================
pause
