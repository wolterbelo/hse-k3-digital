@echo off
rem =====================================================================
rem  HSE K3 Digital - KOSONGKAN DATA (mulai dari nol)
rem  Menghapus SEMUA data K3 (laporan, PTW, inspeksi, CAPA, dokumen, foto, dll.)
rem  Yang TETAP ADA : akun pengguna, profil perusahaan & logo.
rem  Cadangan otomatis dibuat dulu di folder backups\ sebelum menghapus.
rem =====================================================================
setlocal
title HSE K3 - kosongkan data
cd /d "%~dp0backend"

if not exist ".venv\Scripts\activate.bat" (
  echo Folder backend\.venv belum ada. Jalankan siapkan.bat dulu.
  pause
  exit /b 1
)

echo.
echo  PERHATIAN: semua data K3 akan dihapus, kecuali akun pengguna dan profil perusahaan.
echo  Cadangan dibuat otomatis di folder backups\ sebelum data dihapus.
echo.
echo  1. HENTIKAN dulu "Backend" di Panel Kontrol (atau tutup jendela backend).
echo  2. Tekan sembarang tombol untuk melihat daftar data yang akan dihapus.
echo.
pause

call .venv\Scripts\activate.bat
python manage.py kosongkan_data
if errorlevel 1 (
  echo.
  echo Tidak ada data yang diubah.
) else (
  echo.
  echo Nyalakan lagi Backend di Panel Kontrol. Di HP: Keluar lalu Masuk lagi.
)
echo.
pause
