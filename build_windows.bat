@echo off
setlocal enabledelayedexpansion

echo =======================================================
echo   GearCraft 3D - Automated Windows Binary Compiler
echo =======================================================
echo.

:: 1. Check for Python
where python >nul 2>&1
if %errorlevel% neq 0 (
    where py >nul 2>&1
    if %errorlevel% neq 0 (
        echo [ERROR] Python 3.10+ was not found on your system!
        echo Please install Python from https://www.python.org/downloads/
        echo Make sure to check "Add Python to PATH" during installation.
        pause
        exit /b 1
    ) else (
        set "PYTHON_EXE=py -3"
    )
) else (
    set "PYTHON_EXE=python"
)

echo [*] Using Python: %PYTHON_EXE%
%PYTHON_EXE% --version
echo.

:: 2. Set up virtual build environment
if not exist "venv_build" (
    echo [*] Creating clean build virtual environment in .\venv_build ...
    %PYTHON_EXE% -m venv venv_build
)

call venv_build\Scripts\activate.bat

echo [*] Upgrading pip and installing build dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

echo.
echo [*] Compiling standalone gearcraft.exe with PyInstaller...
pyinstaller --noconfirm gearcraft_windows.spec

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Compilation failed!
    pause
    exit /b %errorlevel%
)

:: 3. Copy documentation and licenses
echo [*] Copying README.md and LICENSE into distribution folder...
copy /Y README.md dist\gearcraft\ >nul
copy /Y LICENSE dist\gearcraft\ >nul

:: 4. Create ZIP distribution
echo [*] Compressing into gearcraft-windows-x64.zip ...
powershell -Command "Compress-Archive -Path dist\gearcraft -DestinationPath gearcraft-windows-x64.zip -Force"

echo.
echo =======================================================
echo   SUCCESS! Windows standalone package created:
echo   .\gearcraft-windows-x64.zip
echo =======================================================
echo.
echo Inside the zip:
echo   - gearcraft.exe  (Standalone App - No Python required)
echo   - All bundled OpenCASCADE DLLs
echo   - README.md and LICENSE
echo.
pause
