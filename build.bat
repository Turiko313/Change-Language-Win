@echo off
setlocal
set "CSC=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
pushd "%~dp0" || exit /b 1
"%CSC%" /nologo /target:winexe /platform:anycpu /resource:Settings.ps1,Settings /out:"Windows Settings Changer.exe" Launcher.cs
set "result=%errorlevel%"
popd
if not "%result%"=="0" pause
exit /b %result%
