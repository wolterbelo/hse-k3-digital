# Panduan: dari 0 sampai prototype jalan

Panduan ini berurutan. Kerjakan tahap 1–4 untuk menjalankan prototype, tahap 5 untuk memahami cara
proyek ini dibangun dari nol, tahap 6 untuk memodifikasi, dan tahap 7–8 untuk integrasi & online.

---

## Tahap 0 — Pasang alat kerja

| Alat | Versi | Untuk apa | Link |
|---|---|---|---|
| Python | 3.12 atau lebih baru | backend | python.org (centang "Add to PATH") |
| Node.js | 20 LTS atau lebih baru | web dashboard | nodejs.org |
| Git | terbaru | simpan versi kode | git-scm.com |
| VS Code | terbaru | editor | code.visualstudio.com |
| Flutter SDK + Android Studio | Flutter 3.35+ | aplikasi mobile | docs.flutter.dev |
| Docker Desktop | opsional | jalankan semua sekaligus / deploy | docker.com |

Bisa di Windows langsung atau di WSL2 Ubuntu. Perintah di bawah ditulis untuk keduanya.

Cek instalasi:
```bash
python --version
node --version
git --version
flutter doctor
```

---

## Tahap 1 — Jalankan backend (API)

```bash
cd hse-k3-digital/backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / Mac / WSL:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env              # Windows: copy .env.example .env
python manage.py migrate          # buat tabel database (SQLite: backend/db.sqlite3)
python manage.py seed_demo        # data contoh + 7 akun demo
python manage.py test tests       # pastikan 13 test OK
python manage.py runserver 0.0.0.0:8000
```

Cek:
- http://localhost:8000/admin → login `admin` / `hse12345` → back-office semua tabel.
- http://localhost:8000/api/ → daftar endpoint (setelah login admin).

Membuat akun sungguhan: lewat `/admin` → Pengguna → Tambah, isi `role`, `departemen`, `no_hp`.

---

## Tahap 2 — Jalankan web dashboard

Terminal baru (backend tetap berjalan):
```bash
cd hse-k3-digital/web
npm install
npm run dev
```
Buka http://localhost:5173. Vite meneruskan `/api` ke `localhost:8000` (lihat `vite.config.js`), jadi tidak
perlu atur CORS saat development.

---

## Tahap 3 — Jalankan aplikasi mobile

Ikuti [`mobile/README.md`](../mobile/README.md): `flutter create .`, tambah izin Android, `flutter run`.

---

## Tahap 4 — Uji alur end-to-end (skenario uji)

Gunakan 2 jendela browser (atau 1 browser + 1 jendela incognito) agar bisa login sebagai 2 orang.

| # | Langkah | Hasil yang diharapkan |
|---|---|---|
| 1 | Login `pekerja1`, menu Laporan insiden → Buat laporan, isi + foto | muncul nomor `INS-2026-xxxx` |
| 2 | Login `hse`, buka Notifikasi | ada notifikasi laporan baru |
| 3 | `hse` buka laporan → Tindak lanjut → Diverifikasi | status berubah, `pekerja1` dapat notifikasi, log riwayat bertambah |
| 4 | `pekerja1` ajukan PTW pekerjaan panas | status "Menunggu pengawas" |
| 5 | `hse` coba setujui | ditolak sistem (harus pengawas dulu) |
| 6 | `pengawas` setujui, lalu `hse` setujui | status Aktif, 2 baris riwayat approval |
| 7 | `pengawas` Inspeksi → Mulai inspeksi, beri 1 item "Tidak sesuai" | skor < 100%, muncul CAPA baru di Tindakan perbaikan |
| 8 | `pengawas` CAPA → Mulai → Lapor selesai; `hse` → Terima | status Closed |
| 9 | `pekerja1` menu Darurat → Kirim SOS uji coba | banner merah muncul di dashboard `hse` (≤10 detik) |
| 10 | `hse` → Saya tangani → Selesai | waktu respon tercatat |
| 11 | Kirim data sensor (lihat Tahap 7) dengan H2S 15 ppm | SOS otomatis sumber "Sensor" |
| 12 | HP mode pesawat → lapor bahaya → matikan mode pesawat | laporan terkirim otomatis |

---

## Tahap 5 — Bagaimana proyek ini dibangun dari nol

Kalau ingin mengulang sendiri dari folder kosong (untuk belajar), inilah urutan perintahnya.

### 5.1 Backend Django
```bash
mkdir backend && cd backend
python -m venv .venv && source .venv/bin/activate
pip install django djangorestframework djangorestframework-simplejwt django-cors-headers django-filter pillow python-dotenv dj-database-url
django-admin startproject config .          # membuat config/settings.py, urls.py
mkdir apps
python manage.py startapp incidents apps/incidents   # ulangi untuk ptw, inspections, capa, ...
```
Lalu untuk setiap modul isi 4 file dengan pola yang sama:

| File | Isi | Contoh di proyek ini |
|---|---|---|
| `models.py` | definisi tabel | `apps/incidents/models.py` |
| `serializers.py` | model ↔ JSON + validasi | `apps/incidents/serializers.py` |
| `views.py` | endpoint API + aturan akses + aksi khusus (`@action`) | `apps/incidents/views.py` |
| `admin.py` | tampilan back-office | `apps/incidents/admin.py` |

Daftarkan app di `INSTALLED_APPS`, daftarkan ViewSet di `config/urls.py` (`router.register(...)`), lalu
`makemigrations` + `migrate`.

### 5.2 Web React
```bash
npm create vite@latest web -- --template react
cd web && npm install react-router-dom recharts leaflet
```
Pola halaman: panggil `api("/endpoint/")` di `useEffect`, simpan ke `useState`, tampilkan tabel/form.
Semua pemanggilan API lewat `src/api.js` (token & refresh otomatis).

### 5.3 Flutter
```bash
flutter create --org com.perusahaan hse_k3_mobile
flutter pub add http sqflite path shared_preferences connectivity_plus geolocator image_picker uuid url_launcher
```
Pola offline-first: form → `SyncService.enqueue()` → SQLite outbox → `syncNow()` kirim ke `/api/sync/push/`.

---

## Tahap 6 — Cara memodifikasi (contoh nyata)

### Contoh A: menambah kolom "shift" pada laporan insiden

1. **Model** — `backend/apps/incidents/models.py`, di class `Incident`:
   ```python
   shift = models.CharField(max_length=10, blank=True, choices=[("PAGI","Pagi"),("SIANG","Siang"),("MALAM","Malam")])
   ```
2. **Migrasi**:
   ```bash
   python manage.py makemigrations incidents
   python manage.py migrate
   ```
3. **Serializer** — tambahkan `"shift"` ke `fields` di `IncidentSerializer`.
4. **Web** — `web/src/pages/IncidentForm.jsx`: tambah `shift: "PAGI"` di state awal dan satu `<Field>` select.
5. **Mobile** — `mobile/lib/screens/report_hazard_screen.dart`: tambah dropdown dan `'shift': _shift` di `payload`.
6. Jalankan `python manage.py test tests` untuk memastikan tidak ada yang rusak.

### Contoh B: menambah jenis inspeksi / checklist
Tidak perlu coding: `/admin` → Template checklist → Tambah. Isi `items` dalam format:
```json
[{"item": "Tangga dalam kondisi baik"}, {"item": "Pagar pengaman terpasang"}]
```
Template langsung muncul di web dan di HP setelah sinkron.

### Contoh C: mengubah alur approval PTW (mis. tambah tahap Manajer)
Edit fungsi `_decide` di `backend/apps/ptw/views.py` dan tambahkan status baru di `PermitToWork.STATUS`.
Tambahkan juga labelnya di `web/src/labels.js` dan `mobile/lib/config.dart`.

### Contoh D: mengubah warna / tampilan web
Semua warna ada di `:root` pada `web/src/styles.css`. Label & teks status di `web/src/labels.js`.

### Tempat aturan bisnis penting
| Aturan | Lokasi |
|---|---|
| Siapa boleh apa (peran) | `backend/apps/core/permissions.py` |
| Siapa menerima notifikasi laporan baru | `backend/apps/incidents/services.py` |
| Tenggat CAPA otomatis (7 hari) | `HARI_TENGGAT_DEFAULT` di `apps/inspections/services.py` |
| Ambang batas sensor gas | `IOT_THRESHOLDS` di `backend/config/settings.py` |
| Format nomor dokumen | `NumberedModel` di `apps/core/models.py` & `NUMBER_PREFIX` tiap model |
| Rumus LTIFR / SR | `apps/dashboard/stats.py` |
| Nomor telepon darurat di HP | `mobile/lib/config.dart` |

---

## Tahap 7 — Integrasi

### WhatsApp
1. Daftar ke penyedia WhatsApp gateway (contoh format bawaan: Fonnte), dapatkan token.
2. Di `backend/.env`:
   ```
   NOTIF_CHANNELS=CONSOLE,WHATSAPP
   WA_API_TOKEN=token-anda
   ```
3. Isi `no_hp` setiap pengguna (format `628xxx`). Restart backend.
4. Penyedia lain (Wablas, Qontak, WhatsApp Cloud API): ubah method `send` di `WhatsAppProvider`
   (`apps/notifications/providers.py`).

### Email
Isi `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (untuk Gmail gunakan App Password) dan tambahkan `EMAIL`
ke `NOTIF_CHANNELS`. Tanpa pengaturan, email hanya dicetak di terminal.

### Sensor IoT (gas detector, ESP32)
1. `/admin` → Perangkat IoT → Tambah (`device_id`, nama, lokasi, GPS). Catat `api_key`.
2. Perangkat mengirim HTTP POST tiap 30–60 detik:
   ```bash
   curl -X POST http://SERVER:8000/api/iot/ingest/ \
     -H "X-Device-Key: API_KEY" -H "Content-Type: application/json" \
     -d '{"device_id":"GAS-IPAL-01","readings":[{"parameter":"H2S","nilai":15},{"parameter":"O2","nilai":20.9}]}'
   ```
3. Sesuaikan `IOT_THRESHOLDS` di `settings.py` dengan NAB Permenaker No. 5 Tahun 2018 dan setting alarm
   detektor di lapangan. Nilai bawaan hanyalah contoh.

### Penyimpanan foto di cloud (AWS S3 / Alibaba OSS)
Di `.env`: `USE_S3=True` dan isi `AWS_*`. Untuk Alibaba OSS isi juga `AWS_S3_ENDPOINT_URL`
(mis. `https://oss-ap-southeast-5.aliyuncs.com` untuk region Jakarta).

### Pengingat CAPA harian
Jadwalkan perintah ini setiap pagi (cron Linux atau Task Scheduler Windows):
```bash
python manage.py kirim_pengingat_capa
```

---

## Tahap 8 — Membuat website online (deploy)

### Cara cepat dengan Docker (VPS Linux)
1. Sewa VPS (2 vCPU / 4 GB RAM cukup untuk ratusan pengguna), pasang Docker.
2. Salin folder proyek ke server, buat `backend/.env` dari contoh, ganti `SECRET_KEY`, set `DEBUG=False`.
3. Ganti password database di `docker-compose.yml`.
4. Jalankan:
   ```bash
   docker compose up -d --build
   docker compose exec backend python manage.py createsuperuser
   ```
5. Web: `http://IP-SERVER:8080`. API untuk HP: `http://IP-SERVER:8000`.
6. Arahkan domain (mis. `hse.perusahaan.co.id`) ke IP server, pasang HTTPS dengan Caddy atau
   Nginx + Certbot. **HTTPS wajib** sebelum dipakai pekerja (password & lokasi GPS dikirim lewat jaringan).
7. Di aplikasi mobile, ubah `defaultBaseUrl` di `config.dart` ke `https://hse.perusahaan.co.id`, lalu
   `flutter build apk --release` untuk dibagikan ke pekerja.

### Cadangan data
```bash
docker compose exec db pg_dump -U hse hse_k3 > backup_$(date +%F).sql
```
Jadwalkan harian dan simpan salinannya di luar server.
