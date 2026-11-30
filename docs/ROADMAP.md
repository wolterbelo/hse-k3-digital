# Roadmap: dari prototype ke production

Prototype ini sudah menjalankan semua alur utama di diagram. Berikut pekerjaan yang disarankan sebelum dan
sesudah dipakai penuh di lapangan, diurutkan dari yang paling penting.

## Fase 1 — Uji coba internal (1–2 minggu)
- [ ] Ganti data demo dengan data asli: pengguna, departemen, lokasi area, template checklist perusahaan.
- [ ] Isi `no_hp` semua tim HSE/pengawas, aktifkan WhatsApp gateway.
- [ ] Atur nomor darurat internal (pos security/klinik) di `mobile/lib/config.dart`.
- [ ] Uji 12 skenario di `PANDUAN_MEMULAI.md` Tahap 4 bersama 3–5 pekerja.
- [ ] Sesuaikan ambang batas sensor gas dengan regulasi & detektor yang dipakai.

## Fase 2 — Siap production
- [ ] Deploy di VPS dengan **HTTPS** + PostgreSQL + backup harian otomatis.
- [ ] Pindahkan pengiriman notifikasi ke background worker (Celery + Redis) agar respon API tetap cepat.
- [ ] Push notification ke HP: tambah `firebase_messaging` di Flutter, kirim token ke `PATCH /api/auth/me/`
      (`fcm_token`), isi `FCM_CREDENTIALS_FILE` di backend, tambah `PUSH` ke `NOTIF_CHANNELS`.
      Butuh `pip install google-auth`.
- [ ] Pengingat CAPA harian via cron (`kirim_pengingat_capa`).
- [ ] Rate limiting login (django-axes) dan kebijakan password lebih ketat.
- [ ] Batasi ukuran & jenis file upload; kompres foto di server.

## Fase 3 — Fitur lanjutan
- [ ] Real-time dashboard SOS dengan WebSocket (Django Channels) menggantikan polling 10 detik.
- [ ] Ekspor laporan bulanan P2K3 ke Excel/PDF (statistik, daftar insiden, status CAPA).
- [ ] Laporan investigasi insiden terstruktur (5 Why / fishbone) dan tanda tangan digital PTW.
- [ ] Peta layout pabrik (gambar denah) sebagai pengganti peta jalan untuk lokasi indoor.
- [ ] Modul JSA/HIRADC (identifikasi bahaya & penilaian risiko) yang terhubung ke PTW.
- [ ] Pelatihan & induksi K3: jadwal, absensi, pengingat sertifikat kadaluarsa (data sertifikasi sudah ada).
- [ ] Multi-perusahaan / multi-site (tambah tabel `Site` dan filter per site) bila dipakai di lebih dari satu lokasi.
- [ ] Analitik tren: leading vs lagging indicator, heatmap lokasi rawan.

## Hal yang sengaja disederhanakan di prototype
| Hal | Saat ini | Untuk production |
|---|---|---|
| Notifikasi | sinkron | Celery/RQ |
| SOS di dashboard | polling 10 detik | WebSocket |
| Konflik data offline | server menang | cukup untuk alur lapor-sekali-kirim; tambah versi bila nanti ada edit offline |
| Peta | OpenStreetMap | bisa ganti denah pabrik |
| Push HP | provider siap, app belum | pasang firebase_messaging |

## Setelah penambahan modul K3 (November 2026)
- CSMS kontraktor (prakualifikasi, evaluasi, dokumen K3 kontraktor) belum dibuat.
- Tanda tangan elektronik pada dokumen cetak (saat ini tanda tangan basah setelah dicetak).
- Integrasi langsung ke sistem pelaporan Kemnaker (laporan P2K3 elektronik) dan BPJS Ketenagakerjaan.
- Stok APD (gudang) - saat ini hanya serah terima per pekerja.
- Modul toolbox & APD di HP butuh sinyal; bisa dibuat offline lewat outbox seperti laporan bahaya.
