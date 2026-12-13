@echo off
title FINARQ Backend API (Port 8000)
cd /d "%~dp0"
echo =====================================================================
echo  Starting FINARQ FastAPI Backend on http://127.0.0.1:8000
echo =====================================================================
call .venv\Scripts\activate.bat
python scripts\run_dev.py
pause
