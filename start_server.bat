@echo off
REM Startup script for GPU Job Scheduler on Windows

echo ============================================================
echo  GPU JOB SCHEDULER - STARTUP
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

echo [1/4] Checking Python version...
python --version

echo.
echo [2/4] Verifying dependencies...
python -c "import flask; import sqlalchemy; import pynvml; print('All core dependencies installed')" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Some dependencies missing
    echo Would you like to install them? (Y/N)
    set /p INSTALL_DEPS=
    if /i "%INSTALL_DEPS%"=="Y" (
        echo Installing dependencies...
        pip install -r requirements.txt
    )
)

echo.
echo [3/4] Clearing old database (fresh start)...
python -c "import sqlite3; conn = sqlite3.connect('scheduler.db'); cur = conn.cursor(); cur.execute('DELETE FROM jobs'); conn.commit(); print(f'Cleared {cur.rowcount} old jobs'); conn.close()" 2>nul

echo.
echo [4/4] Starting web server...
echo.
echo ============================================================
echo  Server will start on: http://localhost:5000
echo  Press Ctrl+C to stop
echo ============================================================
echo.

python main.py web --port 5000
