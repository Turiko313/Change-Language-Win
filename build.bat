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
echo Build complete. The .exe can be found in the 'dist' folder.
echo =======================================================
pause
