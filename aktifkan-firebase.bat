@echo off
rem =====================================================================
rem  HSE K3 Digital - mengaktifkan push notifikasi SOS (Firebase)
rem  Syarat: google-services.json sudah di mobile\android\app\
rem          firebase-key.json sudah di backend\
rem  File ini menambahkan baris Gradle & .env secara otomatis (aman diulang).
rem =====================================================================
title HSE K3 - aktifkan Firebase
cd /d "%~dp0"
set "PY=python"
if exist "backend\.venv\Scripts\python.exe" set "PY=backend\.venv\Scripts\python.exe"
"%PY%" "%~dp0mobile\aktifkan_firebase.py"
echo.
pause
