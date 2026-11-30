@echo off
rem =====================================================================
rem  HSE K3 Digital - PANEL KONTROL (pengganti jalankan.bat)
rem  Satu jendela untuk Backend, Web, Eskalasi SOS, dan Pengingat.
rem  Panel terbuka di browser: http://127.0.0.1:8800
rem  Jangan tutup jendela ini selama aplikasi dipakai. Ctrl+C = matikan semua.
rem =====================================================================
title HSE K3 - PANEL KONTROL (jangan ditutup)
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" (
  echo Aplikasi belum disiapkan. Klik dua kali siapkan.bat terlebih dahulu.
  pause
  exit /b 1
)
"backend\.venv\Scripts\python.exe" "%~dp0panel\panel.py" %*
pause
