@echo off
cd /d "%~dp0"
where python >nul 2>nul && (python start.py) || (py start.py)
if errorlevel 1 (
  echo.
  echo Could not start. Install Python from https://www.python.org/downloads/ and tick "Add Python to PATH",
  echo or open dashboard\index.html directly.
)
pause
