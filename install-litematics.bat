@echo off
setlocal
cd /d "%~dp0"
title Import Litematica schematics

powershell.exe -NoProfile -ExecutionPolicy Bypass -STA -File "%~dp0tools\install_litematics.ps1"
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo Import ended with an error. See the message above.
pause
exit /b %RESULT%
