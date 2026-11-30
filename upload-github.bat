@echo off
rem =====================================================================
rem  HSE K3 Digital - UNGGAH / PERBARUI KODE DI GITHUB
rem  Pertama kali: buat repository PRIVATE kosong di github.com (tanpa README),
rem  lalu jalankan file ini dan tempel alamatnya. Berikutnya cukup klik lagi.
rem  File rahasia (.env, kunci Firebase, kunci SSH, database, foto) otomatis ditolak.
rem =====================================================================
setlocal EnableDelayedExpansion
title HSE K3 - upload ke GitHub
cd /d "%~dp0"

where git >nul 2>&1
if errorlevel 1 (
  echo Git belum terpasang. Unduh dan pasang dari https://git-scm.com/download/win
  echo ^(pilihan bawaan saat instalasi sudah benar^), lalu jalankan file ini lagi.
  goto gagal
)
set "PY=python"
if exist "backend\.venv\Scripts\python.exe" set "PY=backend\.venv\Scripts\python.exe"

rem --- identitas penulis commit (sekali saja) ---
for /f "delims=" %%n in ('git config --global user.name 2^>nul') do set "GNAME=%%n"
if not defined GNAME (
  set /p "GNAME=Nama Anda untuk catatan GitHub: "
  set /p "GMAIL=Email akun GitHub Anda: "
  git config --global user.name "!GNAME!"
  git config --global user.email "!GMAIL!"
)

rem --- repository lokal ---
if not exist ".git" (
  echo [1/5] Menyiapkan repository di folder ini...
  git init -b main >nul
  if errorlevel 1 ( git init >nul & git checkout -b main >nul 2>&1 )
) else (
  echo [1/5] Repository sudah ada.
)

echo [2/5] Mengumpulkan perubahan...
git add -A
if errorlevel 1 goto gagal

echo [3/5] Memeriksa file rahasia...
git diff --cached --name-only | "%PY%" deploy\cek_rahasia.py
if errorlevel 1 (
  git reset -q
  goto gagal
)

git diff --cached --quiet
if errorlevel 1 (
  set "PESAN=Pembaruan HSE K3 Digital %date%"
  set /p "PESAN=Keterangan perubahan [Enter = !PESAN!]: "
  git commit -q -m "!PESAN!"
  if errorlevel 1 goto gagal
  echo [4/5] Perubahan dicatat.
) else (
  echo [4/5] Tidak ada perubahan baru sejak upload terakhir.
)

git remote get-url origin >nul 2>&1
if errorlevel 1 (
  echo.
  echo Tempel alamat repository GitHub, contoh:
  echo   https://github.com/nama-akun/hse-k3-digital.git
  set /p "URL=Alamat: "
  git remote add origin "!URL!"
  if errorlevel 1 goto gagal
)

echo [5/5] Mengunggah ke GitHub (jendela login GitHub bisa muncul pertama kali)...
git push -u origin main
if errorlevel 1 goto gagal

echo.
echo ================================================================
echo  SELESAI. Kode sudah ada di GitHub:
git remote get-url origin
echo ================================================================
pause
exit /b 0

:gagal
echo.
echo *** Upload belum berhasil. Baca pesan di atas atau kirim screenshot-nya. ***
pause
exit /b 1
