@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -m venv .venv || goto :error
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto :error
if not exist .env copy .env.example .env
 echo Open http://localhost:8000 in your browser.
.venv\Scripts\python.exe -m uvicorn app:app --host 0.0.0.0 --port 8000
exit /b %errorlevel%
:error
 echo Setup failed. Install Python 3.10 or newer and check internet access.
 pause
 exit /b 1
