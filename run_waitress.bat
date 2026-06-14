@echo off
echo Starting Django with Waitress + Nginx...

REM Start Nginx
start C:\nginx\nginx.exe

REM Activate virtual environment
call venv\Scripts\activate

REM Run Waitress server
python run_waitress.py
pause
