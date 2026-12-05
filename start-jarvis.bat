@echo off
cd /d "%~dp0"
title Jarvis
if not exist ".venv\Scripts\python.exe" (
  echo   Jarvis isn't installed yet. Double-click install-windows.bat first.
  pause
  exit /b 1
)
echo   Starting Jarvis... your browser will open. Keep this window open; close it to stop Jarvis.
".venv\Scripts\python.exe" -m jarvis
pause
