@echo off
setlocal EnableExtensions

set "REPO_ROOT=%~dp0"
set "INSTALLER=%REPO_ROOT%server\scripts\install-islands.ps1"

if not exist "%INSTALLER%" (
    echo [ERROR] Repository-relative island installer not found:
    echo         "%INSTALLER%"
    pause
    exit /b 1
)
where powershell >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Windows PowerShell is required to extract the datapack.
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%INSTALLER%" -RepoRoot "%REPO_ROOT%"
if errorlevel 1 (
    echo.
    echo [ERROR] Island datapack installation failed.
    pause
    exit /b 1
)
echo.
echo Done. If Minecraft is already running, use /reload in its console.
pause
