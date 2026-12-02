@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Install Python 3.10+ from https://www.python.org ^(tick "Add Python to PATH"^).
  pause
  exit /b 1
)
if not exist venv (
  echo First run: setting up, please wait...
  python -m venv venv
  call venv\Scripts\activate.bat
  python -m pip install --quiet -r requirements.txt
) else (
  call venv\Scripts\activate.bat
)
python app.py
pause
