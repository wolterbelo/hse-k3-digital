@echo off
rem =====================================================================
rem  HSE K3 Digital - persiapan SEKALI SAJA (instal pustaka + database)
rem  Klik dua kali file ini dari folder proyek.
rem =====================================================================
title HSE K3 Digital - persiapan
cd /d "%~dp0backend"

echo.
echo [1/5] Membuat virtual environment Python (.venv)...
if not exist ".venv\Scripts\activate.bat" (
  python -m venv .venv || goto gagal
)
call .venv\Scripts\activate.bat

echo.
echo [2/5] Menginstal pustaka Python...
python -m pip install -r requirements.txt || goto gagal

echo.
echo [3/5] Menyiapkan file pengaturan .env...
if not exist ".env" copy .env.example .env >nul

echo.
echo [4/5] Membuat tabel database...
python manage.py migrate || goto gagal

echo.
echo Data contoh (demo) MENGHAPUS semua data K3 yang sudah ada di database ini.
choice /C YT /M "Isi data contoh untuk dicoba? Y = ya, T = tidak"
if errorlevel 2 goto lewatdemo
python manage.py seed_demo --reset || goto gagal
:lewatdemo

echo.
echo [5/5] Menginstal pustaka web (Node.js)...
cd /d "%~dp0web"
call npm install || goto gagal

echo.
echo =====================================================================
echo  SELESAI. Selanjutnya klik dua kali: jalankan.bat
echo =====================================================================
pause
exit /b 0

:gagal
echo.
echo *** GAGAL di langkah di atas. Baca pesan errornya, lalu jalankan ulang siapkan.bat ***
pause
exit /b 1
