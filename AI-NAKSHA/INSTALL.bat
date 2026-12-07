@echo off
setlocal
cd /d "%~dp0"
echo ===== AI NAKSHA installer =====
where python >nul 2>nul || (echo [ERROR] Python 3.10+ not found. Install from https://www.python.org/downloads/ and tick "Add to PATH". & pause & exit /b 1)
where node >nul 2>nul || (echo [ERROR] Node.js 18+ not found. Install from https://nodejs.org/ & pause & exit /b 1)
if not exist database mkdir database
if not exist documentation mkdir documentation
if not exist .env copy .env.example .env >nul
echo.
echo [1/3] Creating Python virtual environment...
if not exist .venv ( python -m venv .venv || (echo [ERROR] Could not create virtual environment. & pause & exit /b 1) )
echo [2/3] Installing backend packages...
call .venv\Scripts\python.exe -m pip install --upgrade pip >nul
call .venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt || (echo [ERROR] Backend install failed. If it mentions Python 3.14, install Python 3.12 from python.org and delete the .venv folder, then run this again. & pause & exit /b 1)
echo [3/3] Installing frontend packages (this can take a few minutes)...
pushd frontend
call npm install || (echo [ERROR] npm install failed. Check your internet connection. & popd & pause & exit /b 1)
popd
echo Initializing database with demo accounts...
call .venv\Scripts\python.exe -m backend.seed || (echo [ERROR] Database setup failed. & pause & exit /b 1)
echo.
echo ===== Done! Now double-click START.bat =====
echo Copilot works offline for Java, C++, Python and ML basics.
echo For real AI on any topic, double-click SET_API_KEY.bat afterwards.
pause
