@echo off
setlocal EnableDelayedExpansion

:: YouTube Transcript API Launcher
:: ================================
:: Activates venv, checks/updates dependencies, and starts the server

echo ============================================
echo   YouTube Transcript API Launcher
echo ============================================
echo.

:: Get the script directory and project root
set "SCRIPT_DIR=%~dp0"
set "PROJECT_ROOT=%SCRIPT_DIR%.."

:: Change to project root
cd /d "%PROJECT_ROOT%"
echo [1/4] Project root: %CD%
echo.

:: Check if .venv exists
if not exist ".venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo        Run 'uv venv' in the project root first.
    pause
    exit /b 1
)

:: Use the project's venv Python directly (avoids conflicts with conda/other envs)
set "PYTHON=%PROJECT_ROOT%\.venv\Scripts\python.exe"

echo [2/4] Using virtual environment Python...
echo       Python:
"%PYTHON%" --version
echo.

:: Check and update requirements
echo [3/4] Checking dependencies...
uv pip install -r requirements.txt --python "%PYTHON%" --quiet
if errorlevel 1 (
    echo [WARNING] uv failed, trying pip...
    "%PYTHON%" -m pip install -r requirements.txt --quiet
)
echo       Dependencies up to date.
echo.

:: Start the server
echo [4/4] Starting API server...
echo.
echo ============================================
echo   Server: http://localhost:8000
echo   Docs:   http://localhost:8000/docs
echo   ReDoc:  http://localhost:8000/redoc
echo ============================================
echo.
echo Press Ctrl+C to stop the server.
echo.

"%PYTHON%" -m uvicorn servers.api.v1.main:app --host 127.0.0.1 --port 8000 --reload

:: Keep window open if server crashes
echo.
echo Server stopped.
pause
