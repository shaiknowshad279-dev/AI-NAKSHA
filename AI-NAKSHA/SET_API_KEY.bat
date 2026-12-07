@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo [ERROR] Not installed yet. Run INSTALL.bat first. & pause & exit /b 1)
.venv\Scripts\python.exe scripts\set_key.py
echo.
pause
