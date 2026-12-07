@echo off
setlocal
cd /d "%~dp0"
if not exist .env if exist .env.example copy .env.example .env >nul
if not exist .venv\Scripts\python.exe (echo [ERROR] Not installed yet. Run INSTALL.bat first. & pause & exit /b 1)
if not exist frontend\node_modules (echo [ERROR] Frontend packages missing. Run INSTALL.bat first. & pause & exit /b 1)
echo Starting backend on http://127.0.0.1:8000 ...
start "AI NAKSHA Backend" cmd /k ".venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 || (echo [ERROR] Backend failed to start. Is port 8000 in use? & pause)"
echo Starting frontend on http://127.0.0.1:5173 ...
start "AI NAKSHA Frontend" cmd /k "cd frontend && npm run dev || (echo [ERROR] Frontend failed to start. Is port 5173 in use? & pause)"
timeout /t 8 >nul
start "" http://127.0.0.1:5173
echo Both servers are running in their own windows. Close those windows to stop AI NAKSHA.
pause
