@echo off
setlocal
cd /d "%~dp0"
title Jarvis - install
echo.
echo   Installing Jarvis...
echo.

rem --- find Python 3.11+ (the "py" launcher comes with the python.org installer)
set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul && set "PY=python"
if not defined PY goto nopython

rem --- private Python environment for Jarvis
if not exist ".venv\Scripts\python.exe" (
  echo   Creating the Jarvis environment...
  %PY% -m venv .venv || goto fail
)
echo   Installing packages (first time takes a few minutes)...
".venv\Scripts\python.exe" -m pip install --upgrade pip -q || goto fail
".venv\Scripts\python.exe" -m pip install -e ".[dev]" -q || goto fail

rem --- name + API key
".venv\Scripts\python.exe" -m jarvis.setup_wizard || goto fail

echo.
echo   Done! Double-click start-jarvis.bat to open Jarvis.
echo.
pause
exit /b 0

:nopython
echo   Python 3.11 or newer is not installed.
echo   1. A download page will open. Install Python and TICK "Add python.exe to PATH".
echo   2. Then double-click install-windows.bat again.
start "" "https://www.python.org/downloads/windows/"
pause
exit /b 1

:fail
echo.
echo   Something went wrong (see the messages above).
echo   Take a screenshot of this window and send it for help.
pause
exit /b 1
