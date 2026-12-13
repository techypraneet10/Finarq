@echo off
title FINARQ Frontend UI (Port 5173)
cd /d "%~dp0frontend"
echo =====================================================================
echo  Starting FINARQ React Frontend on http://localhost:5173
echo =====================================================================
npm run dev
pause
