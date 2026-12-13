@echo off
title FINARQ Launcher
echo =====================================================================
echo  Launching FINARQ Full Stack Platform...
echo =====================================================================
start "" "%~dp0run_backend.bat"
start "" "%~dp0run_frontend.bat"
echo.
echo Both servers have been launched in separate terminal windows!
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://localhost:5173
echo Docs:     http://127.0.0.1:8000/docs
echo.
