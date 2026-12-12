@echo off
setlocal
cd /d "%~dp0"

if not exist "venv" (
    echo [ERROR] Virtual environment 'venv' not found.
    echo Please run 'setup_env.bat' first after installing Python 3.10.
    pause
    exit /b 1
)

echo [INFO] Activating virtual environment...
call venv\Scripts\activate

echo [INFO] Starting backend server...
python server/main.py

pause
