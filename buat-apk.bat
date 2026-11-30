@echo off
rem =====================================================================
rem  HSE K3 Digital - membuat file APK untuk dipasang di HP tanpa kabel
rem  Hasil: HSE-K3.apk di folder proyek. Kirim lewat WhatsApp / Drive / Quick Share.
rem =====================================================================
title HSE K3 Digital - membuat APK
cd /d "%~dp0mobile"

if not exist "android" (
  echo Folder mobile\android belum ada. Salin dari proyek lama terlebih dahulu.
  pause
  exit /b 1
)

echo Alamat server yang tersedia di laptop ini:
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0alamat-ip.ps1"
echo.
echo Alamat server akan menjadi alamat bawaan aplikasi (tetap bisa diubah di layar login).
echo Contoh WiFi kantor : http://192.168.100.35:8000
echo Contoh server online: https://hse.perusahaan.co.id
set "SERVER="
set /p "SERVER=Ketik alamat server lalu Enter (kosongkan = diisi manual di HP): "

echo.
echo Membuat APK... proses pertama bisa 5-15 menit.
call flutter pub get
if errorlevel 1 goto gagal
if defined SERVER (
  call flutter build apk --release "--dart-define=SERVER_URL=%SERVER%"
) else (
  call flutter build apk --release
)
if errorlevel 1 goto gagal

copy /y "build\app\outputs\flutter-apk\app-release.apk" "%~dp0HSE-K3.apk" >nul
echo.
echo =====================================================================
echo  APK siap: %~dp0HSE-K3.apk
echo  Kirim file ini ke HP, buka, lalu ketuk Pasang.
echo =====================================================================
explorer /select,"%~dp0HSE-K3.apk"
pause
exit /b 0

:gagal
echo.
echo *** Pembuatan APK gagal. Kirim screenshot bagian paling bawah pesan error. ***
pause
exit /b 1
