@echo off
setlocal EnableDelayedExpansion

echo ============================================================
echo   CDT-AutoCAD: On-Demand Service Launcher (PC 171)
echo ============================================================

set "SCRIPT_DIR=%~dp0"
set "REPO_ROOT=%SCRIPT_DIR%.."
cd /d "%REPO_ROOT%"

:: Locate Python
set "PYTHON_EXE="
if exist "%REPO_ROOT%\.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%REPO_ROOT%\.venv\Scripts\python.exe"
) else if exist "%REPO_ROOT%\venv\Scripts\python.exe" (
    set "PYTHON_EXE=%REPO_ROOT%\venv\Scripts\python.exe"
) else (
    where python >nul 2>nul
    if !errorlevel! equ 0 (
        set "PYTHON_EXE=python"
    ) else (
        echo [ERROR] Python not found. Please create a virtualenv in .venv or install Python 3.11+.
        exit /b 1
    )
)

:: Configuration
set "PORT=%~1"
if "%PORT%"=="" set "PORT=8811"

set "TRANSPORT=%~2"
if "%TRANSPORT%"=="" set "TRANSPORT=streamable-http"

set "CDT_AUTOCAD_BACKEND=com"
set "CDT_AUTOCAD_COM_PROGID=AutoCAD.Application.26"
set "CDT_AUTOCAD_COM_ATTACH_POLICY=attach_only"
if "%CDT_AUTOCAD_ALLOWED_PATHS%"=="" (
    set "CDT_AUTOCAD_ALLOWED_PATHS=%REPO_ROOT%;%USERPROFILE%\Documents"
)

echo [INFO] Python:     %PYTHON_EXE%
echo [INFO] Backend:    %CDT_AUTOCAD_BACKEND% (%CDT_AUTOCAD_COM_PROGID%)
echo [INFO] Transport:  %TRANSPORT%
echo [INFO] Port:       %PORT%
echo [INFO] Allowed:    %CDT_AUTOCAD_ALLOWED_PATHS%
echo [INFO] Note:       Ensure AutoCAD 2027 is running in the active user desktop session.
echo ------------------------------------------------------------
echo Starting CDT-AutoCAD service...

if "%TRANSPORT%"=="stdio" (
    "%PYTHON_EXE%" -m cdt_autocad.server --transport stdio
) else (
    "%PYTHON_EXE%" -m cdt_autocad.server --transport %TRANSPORT% --host 127.0.0.1 --port %PORT%
)

exit /b %errorlevel%
