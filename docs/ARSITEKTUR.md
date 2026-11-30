# Arsitektur Sistem

Dokumen ini memetakan setiap kotak pada diagram "Skema & Arsitektur Aplikasi HSE K3 Digital" ke kode yang
sebenarnya, lalu menjelaskan bagaimana data mengalir.

## 1. Gambaran besar

```mermaid
flowchart LR
  subgraph Pengguna
    P[Pekerja lapangan<br/>Mobile Flutter]
    H[HSE Officer & Pengawas<br/>Mobile + Web]
    M[Manajemen & Audit<br/>Web Dashboard]
    S[Sensor IoT<br/>gas detector]
  end

  subgraph Backend["Backend Django (API Gateway)"]
    API[REST API + JWT<br/>config/urls.py]
    SYNC[Offline-First Sync<br/>apps/sync]
    SOS[Emergency Response<br/>apps/emergency]
    NOTIF[Push Notifikasi<br/>apps/notifications]
    IOT[IoT Ingest<br/>apps/iot]
    DASH[Statistik K3<br/>apps/dashboard]
  end

  DB[(PostgreSQL)]
  ST[(Storage foto<br/>lokal / S3 / OSS)]
  WA[WhatsApp gateway]
  EM[Email SMTP]
  FCM[Firebase push]

  P -- laporan, PTW, SOS --> SYNC
  H --> API
  M --> DASH
  S -- X-Device-Key --> IOT
  SYNC --> API
  IOT -- nilai > ambang --> SOS
  API --> NOTIF
  SOS --> NOTIF
  NOTIF --> WA & EM & FCM
  API --> DB
  API --> ST
  DASH --> DB
```

## 2. Pemetaan diagram → kode

| Komponen di diagram | Implementasi | File utama |
|---|---|---|
| Pekerja Lapangan (Mobile App – Flutter) | Aplikasi Flutter: lapor bahaya, PTW, SOS, CAPA | `mobile/lib/screens/*` |
| HSE Officer & Pengawas (Mobile/Web) | Peran `HSE_OFFICER` & `PENGAWAS`, bisa di mobile & web | `apps/core/permissions.py` |
| Manajemen & Audit (Web Dashboard) | React dashboard, peran `MANAJEMEN` (baca saja) | `web/src/pages/Dashboard.jsx` |
| API Gateway (Node.js/Django) | **Django REST Framework** + JWT | `backend/config/urls.py` |
| Sistem Push Notifikasi | `notify()` satu pintu → in-app, WhatsApp, email, FCM | `apps/notifications/services.py`, `providers.py` |
| Offline-First Sync | UUID dibuat di HP, `POST /api/sync/push/` idempoten, `GET /api/sync/pull/?since=` | `apps/sync/views.py`, `mobile/lib/services/sync_service.dart` |
| Emergency Response Engine (SOS) | `POST /api/sos/` → broadcast DARURAT ke semua tim | `apps/emergency/` |
| Layanan Cloud & Storage (Alibaba/AWS) | `django-storages` S3-compatible, aktif dengan `USE_S3=True` | `config/settings.py` |
| Sistem Pihak Ketiga (IoT & Notifikasi) | `POST /api/iot/ingest/` + ambang batas → SOS otomatis | `apps/iot/` |
| Laporan & Dashboard (Tren, LTI, Audit) | `GET /api/dashboard/summary/` → LTIFR, SR, TRIFR, tren | `apps/dashboard/stats.py` |
| Tabel USERS / INCIDENTS / PTW / INSPECTIONS / CAPA | Model Django | lihat `SKEMA_DATABASE.md` |

**Mengapa Django, bukan Node.js?** Keduanya ada di diagram. Django dipilih karena (1) panel admin
gratis untuk back-office, (2) migrasi database otomatis, (3) ekosistem Python cocok untuk analisis data K3
dan otomasi laporan Excel/PDF. Struktur API-nya standar REST, jadi frontend tidak peduli backend-nya apa.

## 3. Alur penting

### a. Lapor bahaya saat tidak ada sinyal (offline-first)

```mermaid
sequenceDiagram
  participant HP as Aplikasi HP
  participant DB as SQLite di HP
  participant API as Backend
  participant HSE as Tim HSE
  HP->>HP: buat UUID laporan
  HP->>DB: simpan ke outbox (+ path foto)
  Note over HP: pengguna langsung selesai,<br/>tidak menunggu sinyal
  HP-->>API: (sinyal kembali) POST /api/sync/push/
  API->>API: UUID sudah ada? → "exists" (aman kirim ulang)
  API->>API: buat laporan INS-2026-xxxx
  API->>HSE: notifikasi in-app / WA / push
  API-->>HP: {status: created, nomor}
  HP->>API: POST /api/incidents/{id}/foto/
  HP->>API: GET /api/sync/pull/?since=...
  API-->>HP: status terbaru (mis. sudah diverifikasi)
```

Kunci desainnya: **ID dibuat di HP (UUID)**. Jadi bila sinyal putus di tengah pengiriman lalu HP mengirim
ulang data yang sama, server tidak membuat laporan ganda.

### b. Izin kerja (PTW) berjenjang

```
Pekerja ajukan ──► DIAJUKAN ──(Pengawas setujui)──► DISETUJUI_PENGAWAS ──(HSE setujui)──► AKTIF ──(tutup)──► SELESAI
                       │                                   │
                       └────────(tolak)──► DITOLAK ◄───────┘
```

Setiap keputusan tersimpan di tabel `ptw_ptwapproval` (siapa, kapan, catatan) untuk audit.
Aturan siapa boleh menyetujui tahap mana ada di `apps/ptw/views.py` fungsi `_decide`.

### c. Inspeksi → CAPA otomatis

Setiap item checklist yang bernilai `TIDAK_SESUAI` otomatis menjadi 1 CAPA dengan PIC = inspektur dan
tenggat 7 hari (`apps/inspections/services.py`). Skor < 70% mengirim notifikasi ke HSE officer.

### d. SOS & sensor IoT

- Tombol SOS di HP: tahan 2 detik → `POST /api/sos/` dengan GPS. Bila gagal (tidak ada sinyal), SOS
  disimpan di antrian **dan** layar langsung menyuruh pengguna menelepon nomor darurat.
- Sensor: perangkat mengirim `POST /api/iot/ingest/`. Nilai di atas ambang `ALARM`
  (`IOT_THRESHOLDS` di `settings.py`) membuat SOS otomatis, maksimal 1 kali per 10 menit per perangkat.
- Web dashboard memeriksa SOS aktif setiap 10 detik dan menampilkan banner merah di semua halaman.

## 4. Keamanan

- Login JWT: access token 8 jam (1 shift), refresh token 30 hari.
- Hak akses per peran di `apps/core/permissions.py`. Pekerja hanya melihat datanya sendiri.
- Laporan yang sudah diproses HSE tidak bisa diubah pelapor; setiap perubahan status tercatat di log.
- Perangkat IoT memakai API key per perangkat (header `X-Device-Key`), hanya admin yang bisa melihatnya.
- Foto di S3/OSS memakai URL bertanda tangan (tidak publik).

## 5. Batasan prototype (lihat ROADMAP.md)

- Notifikasi dikirim langsung (sinkron). Untuk ratusan pengguna, pindahkan ke Celery/RQ.
- Dashboard SOS memakai polling 10 detik; untuk real-time penuh gunakan WebSocket (Django Channels).
- Konflik edit offline: server menang (laporan baru tidak diedit dari HP setelah terkirim).
