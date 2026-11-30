@echo off
rem =====================================================================
rem  HSE K3 Digital - menjalankan backend + web sekaligus
rem  Membuka 2 jendela (BACKEND dan WEB). Jangan tutup selama aplikasi dipakai.
rem  Untuk berhenti: tutup kedua jendela itu.
rem =====================================================================
title HSE K3 Digital - peluncur
cd /d "%~dp0"

if not exist "backend\.venv\Scripts\activate.bat" (
  echo Aplikasi belum disiapkan. Klik dua kali siapkan.bat terlebih dahulu.
  pause
  exit /b 1
)

start "HSE K3 - BACKEND (jangan ditutup)" cmd /k "cd /d "%~dp0backend" && call .venv\Scripts\activate.bat && python manage.py migrate && python manage.py runserver 0.0.0.0:8000"
start "HSE K3 - WEB (jangan ditutup)" cmd /k "cd /d "%~dp0web" && npm run dev"
if exist "%~dp0backend\eskalasi.bat" start "HSE K3 - ESKALASI SOS" /min "%~dp0backend\eskalasi.bat"

echo Menunggu server siap...
timeout /t 10 /nobreak >nul
start "" http://localhost:5173

echo.
echo Web dibuka di http://localhost:5173
echo.
echo Alamat server untuk aplikasi HP di WiFi yang sama (pilih yang Wi-Fi):
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0alamat-ip.ps1"
echo Lewat kabel USB (jalankan-hp.bat): http://127.0.0.1:8000
echo.
echo Jendela ini boleh ditutup. Server tetap jalan di jendela BACKEND dan WEB.
pause
exit /b 0
