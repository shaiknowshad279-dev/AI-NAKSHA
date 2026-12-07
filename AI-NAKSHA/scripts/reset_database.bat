@echo off
cd /d "%~dp0\.."
del database\naksha.db 2>nul
.venv\Scripts\python.exe -m backend.seed
pause
