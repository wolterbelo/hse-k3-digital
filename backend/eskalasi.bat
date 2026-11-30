@echo off
rem =====================================================================
rem  Eskalasi SOS: setiap 60 detik memeriksa SOS yang belum ditangani lalu
rem  mengirim ulang ke HP tim tanggap darurat. Dibuka otomatis oleh jalankan.bat
rem  (jendela kecil/minimize). Biarkan tetap berjalan.
rem =====================================================================
title HSE K3 - ESKALASI SOS (jangan ditutup)
cd /d "%~dp0"
call .venv\Scripts\activate.bat
rem tunggu backend selesai migrate saat baru dinyalakan
timeout /t 20 /nobreak >nul
:ulang
python manage.py eskalasi_sos
timeout /t 60 /nobreak >nul
goto ulang
