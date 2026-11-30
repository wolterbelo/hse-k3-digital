# HSE K3 Digital

Prototype aplikasi K3 (Keselamatan dan Kesehatan Kerja) lengkap, dibangun dari nol sesuai skema arsitektur:
pelaporan bahaya, izin kerja berbahaya (PTW), inspeksi checklist, tindakan perbaikan (CAPA), tombol darurat (SOS),
integrasi sensor IoT, notifikasi WhatsApp/email/push, sinkronisasi offline, dan dashboard statistik K3 (LTIFR, Severity Rate).

Modul tambahan: HIRADC & JSA, toolbox meeting, pelatihan & safety induction, sertifikat kompetensi,
pemeriksaan kesehatan (MCU) & pengukuran lingkungan kerja, limbah B3 (logbook & neraca), serah terima APD,
simulasi tanggap darurat, rapat P2K3, daftar induk dokumen SMK3, dan **pustaka 18 dokumen standar K3** yang bisa
dicetak / disimpan PDF sesuai peraturan Indonesia (lihat [`docs/DOKUMEN_K3.md`](docs/DOKUMEN_K3.md)).

| Bagian | Pengguna | Teknologi | Folder |
|---|---|---|---|
| **API Gateway / Backend** | semua aplikasi | Python 3.12+, Django 5.2+/6, Django REST Framework, JWT | `backend/` |
| **Web Dashboard** | HSE officer, pengawas, manajemen & audit | React 19, Vite, Recharts, Leaflet (peta) | `web/` |
| **Mobile App** | pekerja lapangan, pengawas | Flutter 3.35+, SQLite (offline-first) | `mobile/` |
| **Database** | | SQLite (uji coba) / PostgreSQL 16 (production) | |
| **Penyimpanan foto** | | folder lokal / AWS S3 / Alibaba OSS | |
| **Deploy** | | Docker Compose, Nginx, Gunicorn | `docker-compose.yml` |

## Windows: sekali klik

1. `siapkan.bat` - sekali saja: membuat `.venv`, instal pustaka, membuat database, `npm install`.
2. `jalankan.bat` - setiap hari: membuka jendela BACKEND (port 8000) dan WEB (port 5173), browser, dan menampilkan alamat server untuk HP.
- `panel.bat` - Panel Kontrol di http://127.0.0.1:8800: satu jendela untuk Backend, Web, Eskalasi SOS, Pengingat (status, tombol, log).
3. `jalankan-hp.bat` - HP lewat kabel USB: `adb reverse tcp:8000 tcp:8000` lalu `flutter run`.
4. `siapkan-wifi.bat` - sekali saja untuk HP lewat WiFi: buka port 8000 di firewall (jaringan Private), tampilkan IP laptop.
5. `buat-apk.bat` - membuat `HSE-K3.apk` (alamat server bisa ditanam: `--dart-define=SERVER_URL=...`) untuk dipasang tanpa kabel.
6. `backend\pengingat.bat` - pengingat harian, dijadwalkan lewat Task Scheduler.
7. `backend\eskalasi.bat` - dibuka otomatis oleh `jalankan.bat`: kirim ulang SOS yang belum ditangani tiap 2 menit.

## Coba dalam 5 menit

Butuh: Python 3.12+ dan Node.js 20+.

```bash
# 1) Backend (terminal 1)
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows   |  source .venv/bin/activate  (Linux/Mac/WSL)
pip install -r requirements.txt
copy .env.example .env             # Windows   |  cp .env.example .env
python manage.py migrate
python manage.py seed_demo         # isi data contoh
python manage.py runserver 0.0.0.0:8000

# 2) Web dashboard (terminal 2)
cd web
npm install
npm run dev
```

Buka **http://localhost:5173** dan login:

| Username | Peran | Yang bisa dicoba |
|---|---|---|
| `hse` | HSE Officer | dashboard, verifikasi laporan, approval PTW tahap 2, verifikasi CAPA, tangani SOS |
| `pengawas` | Pengawas | approval PTW tahap 1, inspeksi |
| `manajer` | Manajemen | dashboard & semua data (baca saja) |
| `pekerja1` | Pekerja lapangan | lapor bahaya, ajukan PTW, SOS |
| `admin` | Administrator | semua + back-office di http://localhost:8000/admin |

Password semua akun demo: **`hse12345`**

Aplikasi mobile: lihat [`mobile/README.md`](mobile/README.md).

## Menjalankan test

```bash
cd backend
python manage.py test tests     # 36 test: alur inti, modul K3, push & eskalasi SOS
```

## Pengingat otomatis (jadwalkan harian)

```bash
python manage.py kirim_pengingat_capa   # CAPA H-2 & terlambat
python manage.py kirim_pengingat_k3     # sertifikat, MCU, APD, limbah B3, dokumen SMK3
```
Windows: `backend\pengingat.bat` (atau Task Scheduler). Server produksi: salin jadwal dari `deploy/crontab.txt`
(backup, pengingat, dan eskalasi SOS tiap menit).

## Struktur proyek

```
hse-k3-digital/
├── README.md                  ← file ini
├── docker-compose.yml         ← jalankan semua (Postgres + backend + web) dengan 1 perintah
├── docs/
│   ├── PANDUAN_MEMULAI.md     ← langkah dari 0 sampai prototype & cara modifikasi
│   ├── ARSITEKTUR.md          ← peta komponen diagram → kode, alur data
│   ├── SKEMA_DATABASE.md      ← ERD & kamus data setiap tabel
│   ├── schema.sql             ← DDL PostgreSQL (referensi)
│   ├── API.md                 ← daftar endpoint + contoh request
│   ├── DOKUMEN_K3.md          ← daftar dokumen standar K3 & dasar peraturannya
│   └── ROADMAP.md             ← dari prototype ke production
├── backend/                   ← Django REST API
│   ├── config/                ← settings.py, urls.py
│   ├── apps/
│   │   ├── core/              ← model dasar (UUID, nomor dokumen), hak akses per peran, seed_demo
│   │   ├── accounts/          ← Tabel USERS + sertifikasi K3
│   │   ├── incidents/         ← Tabel INCIDENTS + foto + log audit
│   │   ├── ptw/               ← Tabel PTW + approval berjenjang
│   │   ├── inspections/       ← Tabel INSPECTIONS + template checklist
│   │   ├── capa/              ← Tabel CORRECTIVE ACTIONS + pengingat tenggat
│   │   ├── emergency/         ← Emergency Response Engine (SOS)
│   │   ├── notifications/     ← Sistem Push Notifikasi (in-app, WhatsApp, email, FCM)
│   │   ├── iot/               ← Integrasi sensor IoT (gas detector, dll.)
│   │   ├── sync/              ← Offline-First Sync (push/pull)
│   │   ├── dashboard/         ← statistik K3 & man-hours
│   │   ├── risk/              ← HIRADC & JSA (matriks risiko 5x5)
│   │   ├── training/          ← pelatihan, safety induction, toolbox meeting
│   │   ├── health/            ← MCU (rahasia) & pengukuran lingkungan kerja
│   │   ├── environment/       ← limbah B3: jenis, logbook, neraca
│   │   ├── ppe/               ← serah terima APD
│   │   └── compliance/        ← profil perusahaan, rapat P2K3, dokumen SMK3, laporan semester, pengingat
│   └── tests/test_api.py
├── web/                       ← React dashboard
│   └── src/ (pages/, pages/k3/, components/Resource.jsx, cetak/ = dokumen standar, api.js, labels.js, styles.css)
└── mobile/                    ← Flutter app
    └── lib/ (screens/, services/, widgets/, config.dart)
```

Mulai dari [`docs/PANDUAN_MEMULAI.md`](docs/PANDUAN_MEMULAI.md).

## Online untuk tim di luar daerah (HTTPS)

```bash
cp .env.prod.example .env.prod      # isi DOMAIN, POSTGRES_PASSWORD, SECRET_KEY
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
docker compose -f docker-compose.prod.yml --env-file .env.prod exec backend python manage.py createsuperuser
```
Caddy (`deploy/Caddyfile`) mengurus sertifikat HTTPS otomatis. Jadwal backup, pengingat, dan eskalasi SOS: `deploy/crontab.txt`.

**Deploy gratis (Oracle Cloud Always Free + DuckDNS):** buat server Ubuntu di Oracle, buka port 80/443 di Security List,
buat subdomain DuckDNS, lalu klik `deploy-server.bat` di laptop. Skrip `deploy/pasang-server.sh` memasang Docker,
firewall, `.env.prod` acak, container, akun admin, dan semua jadwal. Klik lagi untuk memperbarui (backup otomatis dulu).
Panduan lengkap: `docs/peta-jalan.html` bagian Produksi.
Push SOS: taruh `firebase-key.json` di folder `secrets/` lalu isi `FCM_CREDENTIALS_FILE=/app/secrets/firebase-key.json` di `.env.prod`.
Aplikasi mobile cukup diarahkan ke `https://DOMAIN-ANDA`.

## Menyimpan kode di GitHub

Buat repository **Private** kosong di github.com (tanpa README/.gitignore), lalu klik `upload-github.bat`
dan tempel alamat repository-nya. Klik lagi setiap kali ingin mengunggah perubahan.
`deploy/cek_rahasia.py` membatalkan upload bila ada file rahasia/data pribadi yang ikut
(`.env`, kunci Firebase, `google-services.json`, kunci SSH, keystore APK, database, foto, APK).
