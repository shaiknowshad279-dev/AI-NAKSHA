@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo [ERROR] Not installed yet. Run INSTALL.bat first. & pause & exit /b 1)
.venv\Scripts\python.exe -m backend.check_copilot
echo.
pause
