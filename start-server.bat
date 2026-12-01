@echo off
setlocal EnableExtensions

set "SERVER_LAUNCHER=%~dp0server\start.bat"
if not exist "%SERVER_LAUNCHER%" (
    echo [ERROR] Could not find the server launcher inside this repository:
    echo         "%SERVER_LAUNCHER%"
    pause
    exit /b 1
)
call "%SERVER_LAUNCHER%"
exit /b %ERRORLEVEL%
