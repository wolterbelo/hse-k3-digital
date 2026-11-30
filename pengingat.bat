@echo off
rem Pengingat harian CAPA + kepatuhan K3. Dijadwalkan lewat Task Scheduler (lihat panduan).
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python manage.py kirim_pengingat_capa
python manage.py kirim_pengingat_k3
