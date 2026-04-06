@echo off
echo ========================================
echo    GitHub Auto Push Script
echo ========================================
echo.
powershell -ExecutionPolicy Bypass -File "%~dp0auto-push.ps1"
echo.
echo ========================================
echo Press any key to close...
pause >nul