@echo off
rem =====================================================================
rem  HSE K3 Digital - memasang & menjalankan aplikasi di HP lewat kabel USB
rem  Syarat: jalankan.bat sudah berjalan, HP tersambung kabel USB, USB debugging aktif.
rem  Di layar login aplikasi isi server: http://127.0.0.1:8000
rem =====================================================================
title HSE K3 Digital - aplikasi HP
cd /d "%~dp0mobile"

if not exist "android" (
  echo Folder mobile\android belum ada.
  echo Salin dari proyek lama, contoh:
  echo   xcopy /E /I D:\hse-k3-digital\hse-k3-digital\mobile\android "%~dp0mobile\android"
  pause
  exit /b 1
)

set "ADB=adb"
where adb >nul 2>nul || set "ADB=%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"

"%ADB%" reverse tcp:8000 tcp:8000
if errorlevel 1 (
  echo.
  echo HP tidak terdeteksi. Cek kabel USB, aktifkan USB debugging, lalu izinkan komputer ini di HP.
  pause
  exit /b 1
)
echo Port 8000 HP sudah diarahkan ke laptop.

call flutter pub get
call flutter run
pause
