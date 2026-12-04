@echo off
cd /d "%~dp0"
:: Set title of the Command Prompt window
title ICH-Ticketing Management System - Production Server

echo ============================================================
echo   [ICH] ICH-TICKETING MANAGEMENT SYSTEM - WINDOWS LAUNCHER
echo ============================================================
echo.

:: 1. Check for Python installation and define PYTHON_CMD
set PYTHON_CMD=

:: Test if 'py' launcher works
py -3 -c "import sys" >nul 2>nul
if %errorlevel% equ 0 (
    set PYTHON_CMD=py -3
    goto python_found
)

py -c "import sys" >nul 2>nul
if %errorlevel% equ 0 (
    set PYTHON_CMD=py
    goto python_found
)

:: Test if 'python' works and is not the MS Store redirect stub
python -c "import sys" >nul 2>nul
if %errorlevel% equ 0 (
    set PYTHON_CMD=python
    goto python_found
)

:: If we reach here, no valid Python installation was detected or it redirected to the MS Store
echo [ERROR] Python was not found or is pointing to the Windows App Store placeholder!
echo.
echo Please follow these steps to resolve this:
echo 1. Download and install Python from https://www.python.org/downloads/
echo 2. Check the box "Add Python to PATH" during installation.
echo 3. Disable the Windows App Execution Aliases:
echo    - Open the Windows Start Menu, search for "Manage app execution aliases".
echo    - Scroll down and turn OFF the toggles for "python.exe" and "python3.exe".
echo.
pause
exit /b 1

:python_found
echo [INFO] Using Python command: %PYTHON_CMD%
echo.

:: 2. Setup/Verify Virtual Environment (recreate if missing or copied from another OS/machine)
set RECREATE_VENV=0
if not exist "venv\Scripts\python.exe" (
    set RECREATE_VENV=1
) else (
    "venv\Scripts\python.exe" -c "import sys" >nul 2>nul
    if errorlevel 1 set RECREATE_VENV=1
)

if %RECREATE_VENV% equ 1 (
    if exist "venv" (
        echo [INFO] Existing virtual environment is incompatible with this machine. Recreating...
        rmdir /s /q "venv"
    ) else (
        echo [INFO] Virtual environment not found. Creating one...
    )
    %PYTHON_CMD% -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment!
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created successfully.
)

:: 3. Activate Virtual Environment
echo [INFO] Activating virtual environment...
call "venv\Scripts\activate.bat"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment!
    pause
    exit /b 1
)

:: 4. Set Flask environment variables
set FLASK_APP=app.py
set FLASK_ENV=production

:: 5. Auto-create .env file if it doesn't exist
if not exist ".env" (
    if exist ".env.example" (
        echo [INFO] .env file not found. Copying from .env.example...
        copy ".env.example" ".env" >nul
        echo [SUCCESS] Created .env file. Please update SECRET_KEY if needed.
    )
)

:: 5. Install/Upgrade Dependencies (skip failure if offline and deps are already installed)
echo [INFO] Installing / updating required dependencies...
python -m pip install --upgrade pip >nul 2>nul
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    python -c "import flask, flask_login, flask_sqlalchemy, flask_migrate, dotenv, waitress" >nul 2>nul
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install dependencies!
        pause
        exit /b 1
    )
    echo [WARN] Could not reach package index, continuing with existing dependencies.
)
echo [SUCCESS] All dependencies are ready.
echo.

:: 6. Launch Production Server
"venv\Scripts\python.exe" run_production.py
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Database migration or server startup failed.
    pause
    exit /b 1
)

:: Deactivate venv on exit
call deactivate
