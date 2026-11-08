@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>&1
if %errorlevel% neq 0 (
    where py >nul 2>&1
    if %errorlevel% neq 0 (
        echo [ERROR] Python 3.10+ is required to run GearCraft.
        echo Please install Python from https://www.python.org/downloads/
        pause
        exit /b 1
    ) else (
        set "PY=py -3"
    )
) else (
    set "PY=python"
)

%PY% run.py %*
if %errorlevel% neq 0 (
    pause
)
