@echo off
rem =====================================================================
rem  HSE K3 Digital - persiapan koneksi HP lewat WiFi (SEKALI SAJA)
rem  - membuka port 8000 di Windows Firewall untuk jaringan Private
rem  - (opsional) menjadikan WiFi saat ini sebagai jaringan Private
rem  - menampilkan alamat server yang diisi di aplikasi HP
rem  Butuh izin Administrator (akan diminta otomatis).
rem =====================================================================
net session >nul 2>&1
if errorlevel 1 (
  echo Meminta izin Administrator...
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
title HSE K3 Digital - persiapan WiFi
cd /d "%~dp0"

echo.
echo [1/3] Membuka port 8000 di Windows Firewall...
netsh advfirewall firewall delete rule name="HSE K3 backend 8000" >nul 2>&1
netsh advfirewall firewall add rule name="HSE K3 backend 8000" dir=in action=allow protocol=TCP localport=8000 profile=private,domain
if errorlevel 1 goto gagal

echo.
echo [2/3] Jenis jaringan saat ini:
powershell -NoProfile -Command "Get-NetConnectionProfile | ForEach-Object { '  ' + $_.InterfaceAlias + ' / ' + $_.Name + ' : ' + $_.NetworkCategory }"
echo.
echo Port 8000 hanya dibuka untuk jaringan Private (kantor / rumah), bukan Public (kafe, bandara).
echo Bila WiFi Anda tertulis Public dan ini WiFi kantor/rumah yang dipercaya, ubah ke Private.
choice /C YT /M "Ubah semua jaringan Public yang tersambung sekarang menjadi Private? Y = ya, T = tidak"
if errorlevel 2 goto lewat
powershell -NoProfile -Command "Get-NetConnectionProfile | Where-Object NetworkCategory -eq 'Public' | Set-NetConnectionProfile -NetworkCategory Private"
echo Sudah diubah ke Private.
:lewat

echo.
echo [3/3] Alamat server untuk diisi di aplikasi HP (pilih yang Wi-Fi):
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0alamat-ip.ps1"
echo.
echo Tes dari browser HP (WiFi yang sama): buka alamat di atas + /api/
echo Bila muncul tulisan "Authentication credentials were not provided", koneksi berhasil.
echo Pastikan jalankan.bat sudah berjalan saat mengetes.
pause
exit /b 0

:gagal
echo *** Gagal membuka port firewall. ***
pause
exit /b 1
