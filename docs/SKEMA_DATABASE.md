# Skema Database

Sumber kebenaran skema adalah model Django di `backend/apps/*/models.py`. Perubahan skema dilakukan dengan
mengubah model lalu `python manage.py makemigrations && python manage.py migrate`.
DDL PostgreSQL lengkap untuk referensi ada di [`schema.sql`](schema.sql).

## ERD

```mermaid
erDiagram
  USERS ||--o{ SERTIFIKASI : memiliki
  USERS ||--o{ INCIDENTS : melapor
  USERS ||--o{ PTW : mengajukan
  USERS ||--o{ INSPECTIONS : menginspeksi
  USERS ||--o{ CAPA : "PIC"
  USERS ||--o{ NOTIFICATIONS : menerima
  USERS ||--o{ SOS_ALERT : menekan
  INCIDENTS ||--o{ INCIDENT_PHOTO : punya
  INCIDENTS ||--o{ INCIDENT_LOG : "jejak audit"
  INCIDENTS ||--o{ CAPA : "sumber"
  INCIDENTS ||--o{ INSPECTIONS : "inspeksi lanjutan"
  INSPECTIONS ||--o{ CAPA : "sumber (otomatis)"
  INSPECTIONS ||--o{ INSPECTION_PHOTO : punya
  CHECKLIST_TEMPLATE ||--o{ INSPECTIONS : dipakai
  PTW ||--o{ PTW_APPROVAL : "riwayat approval"
  IOT_DEVICE ||--o{ SENSOR_READING : mengirim
  IOT_DEVICE ||--o{ SOS_ALERT : "alarm otomatis"

  USERS {
    uuid id PK
    string username
    string role "PEKERJA|PENGAWAS|HSE_OFFICER|MANAJEMEN|ADMIN"
    string departemen
    string no_hp "untuk WhatsApp"
    string fcm_token "untuk push"
  }
  INCIDENTS {
    uuid id PK
    string nomor "INS-2026-0001"
    uuid pelapor_id FK
    string kategori
    string tingkat_keparahan
    text deskripsi
    decimal latitude
    decimal longitude
    datetime waktu_kejadian
    string status
    int hari_hilang
  }
  PTW {
    uuid id PK
    string nomor "PTW-2026-0001"
    uuid pemohon_id FK
    string jenis_pekerjaan
    string lokasi
    datetime mulai
    datetime selesai
    json apd
    string status
  }
  INSPECTIONS {
    uuid id PK
    string nomor "INSP-2026-0001"
    uuid inspektur_id FK
    string tipe
    json checklist_json
    decimal skor
    datetime tanggal
  }
  CAPA {
    uuid id PK
    string nomor "CAPA-2026-0001"
    string sumber_tipe "INSIDEN|INSPEKSI|LAINNYA"
    uuid incident_id FK
    uuid inspection_id FK
    uuid pic_id FK
    text tindakan
    date tenggat
    string status
  }
```

## Perbedaan dari diagram awal (dan alasannya)

| Diagram | Implementasi | Alasan |
|---|---|---|
| `id` angka (implisit) | **UUID** di semua tabel utama | HP bisa membuat ID saat offline tanpa bentrok |
| — | kolom `nomor` (INS-2026-0001) | nomor dokumen yang mudah dibaca & dirujuk di rapat P2K3 |
| `users.sertifikasi` (1 kolom) | tabel **`accounts_sertifikasi`** | 1 orang bisa punya banyak sertifikat (AK3U, SIO, P3K) dengan masa berlaku masing-masing |
| `incidents.foto` (1 kolom) | tabel **`incidents_incidentphoto`** | 1 laporan bisa banyak foto |
| `ptw.approval` (1 kolom) | tabel **`ptw_ptwapproval`** | approval 2 tahap, setiap keputusan tercatat untuk audit |
| `capa.sumber_id` | `sumber_tipe` + FK `incident_id` / `inspection_id` | integritas data terjaga database (FK), `sumber_id` tetap tersedia di API |
| — | `incidents_incidentlog` | jejak audit setiap perubahan status |
| — | `inspections_checklisttemplate` | checklist bisa diatur tanpa ubah kode |
| — | `emergency_sosalert`, `iot_device`, `iot_sensorreading` | Emergency Response Engine & IoT di diagram |
| — | `notifications_notification` | log semua notifikasi (bukti pemberitahuan) |
| — | `dashboard_manhours` | dasar hitung LTIFR & Severity Rate |

## Kamus data ringkas

### accounts_user
| Kolom | Tipe | Keterangan |
|---|---|---|
| id | uuid PK | |
| username, password | | login |
| first_name, last_name, email | | |
| role | varchar(20) | `PEKERJA`, `PENGAWAS`, `HSE_OFFICER`, `MANAJEMEN`, `ADMIN` |
| nik_karyawan, departemen, jabatan | varchar | |
| no_hp | varchar(20) | format `628xxx`, dipakai notifikasi WhatsApp |
| fcm_token | varchar(255) | token push notification HP |

### incidents_incident
| Kolom | Tipe | Keterangan |
|---|---|---|
| nomor | varchar unik | otomatis `INS-<tahun>-<urut>` |
| pelapor_id | FK user | |
| kategori | varchar | `UNSAFE_ACT`, `UNSAFE_CONDITION`, `NEAR_MISS`, `FIRST_AID`, `MEDICAL`, `LTI`, `FATALITY`, `PROPERTY_DAMAGE`, `ENVIRONMENT`, `FIRE` |
| tingkat_keparahan | varchar | `RENDAH`, `SEDANG`, `TINGGI`, `KRITIS` |
| judul, deskripsi, lokasi | text | |
| latitude, longitude | decimal(10,7) | GPS |
| waktu_kejadian | timestamptz | |
| status | varchar | `DILAPORKAN` → `DIVERIFIKASI` → `INVESTIGASI` → `SELESAI` / `DITOLAK` |
| nama_korban, hari_hilang | | untuk kasus cedera; `hari_hilang` dipakai Severity Rate |
| diverifikasi_oleh_id, diverifikasi_pada, catatan_verifikasi, akar_masalah | | tindak lanjut HSE |

### ptw_permittowork
| Kolom | Keterangan |
|---|---|
| jenis_pekerjaan | `PANAS`, `KETINGGIAN`, `RUANG_TERBATAS`, `LISTRIK`, `PENGGALIAN`, `ANGKAT_BERAT`, `BAHAN_KIMIA`, `UMUM` |
| mulai, selesai | jadwal (divalidasi selesai > mulai) |
| bahaya, pengendalian, apd | JSON list, mis. `["Helm","Body harness"]` |
| status | `DIAJUKAN`, `DISETUJUI_PENGAWAS`, `AKTIF`, `SELESAI`, `DITOLAK`, `DIBATALKAN` |

### inspections_inspection
| Kolom | Keterangan |
|---|---|
| checklist_json | `[{"item": "...", "hasil": "SESUAI/TIDAK_SESUAI/NA", "catatan": ""}]` |
| skor | dihitung otomatis: SESUAI / (SESUAI + TIDAK_SESUAI) × 100 |
| jumlah_temuan | jumlah TIDAK_SESUAI |
| buat_capa_otomatis | bila true, setiap temuan menjadi CAPA |

### capa_correctiveaction
| Kolom | Keterangan |
|---|---|
| sumber_tipe | `INSIDEN`, `INSPEKSI`, `LAINNYA` |
| pic_id | penanggung jawab |
| jenis / prioritas | `KOREKTIF`/`PREVENTIF`, `RENDAH`/`SEDANG`/`TINGGI` |
| tenggat | tanggal; "terlambat" = status masih terbuka & tenggat < hari ini |
| status | `TERBUKA` → `PROSES` → `SELESAI` → `TERVERIFIKASI` |
| bukti, catatan_penyelesaian | bukti foto/dokumen penyelesaian |

### emergency_sosalert
`sumber` (`MANUAL`/`IOT`), `jenis`, `pesan`, GPS, `status` (`AKTIF`, `DITANGANI`, `SELESAI`, `FALSE_ALARM`),
`ditangani_oleh_id`, `ditangani_pada` → waktu respon dihitung otomatis.

### iot_sensorreading
`device_id`, `parameter` (H2S, CO, O2, LEL, SUHU, KEBISINGAN), `nilai`, `satuan`, `status` (NORMAL/WARNING/ALARM), `waktu`.
Memakai ID angka (bukan UUID) karena jumlah datanya sangat banyak.

### dashboard_manhours
`periode` (tanggal 1 tiap bulan), `jumlah_pekerja`, `total_jam`. Isi tiap bulan dari data absensi.

## Rumus statistik K3 (`apps/dashboard/stats.py`)

| Indikator | Rumus |
|---|---|
| LTIFR (Frequency Rate) | jumlah LTI × 1.000.000 ÷ total jam kerja orang |
| Severity Rate | jumlah hari kerja hilang × 1.000.000 ÷ total jam kerja orang |
| TRIFR | (Medical + LTI + Fatal) × 1.000.000 ÷ total jam kerja orang |
| Hari tanpa LTI | hari ini − tanggal LTI terakhir |
| CAPA close rate | CAPA terverifikasi ÷ total CAPA tahun berjalan |

## Tabel modul tambahan K3

| Tabel | Modul | Isi utama | Relasi |
|---|---|---|---|
| `risk_hiradc` | risk | nomor HIRA-, judul, departemen, area, tanggal, tanggal_tinjau, revisi, `items` (JSON baris bahaya + skor), status | dibuat_oleh, disetujui_oleh → users |
| `risk_jsa` | risk | nomor JSA-, pekerjaan, lokasi, `apd` (JSON), `langkah` (JSON), status | ptw → ptw_permittowork |
| `training_training` | training | nomor TRN-, jenis, judul, tanggal, durasi_jam, instruktur, lembaga, nilai_lulus | |
| `training_trainingparticipant` | training | nama (tamu), perusahaan, hadir, nilai_pre, nilai_post | training, user |
| `training_toolboxmeeting` | training | nomor TBM-, waktu, lokasi, topik, materi, bahaya_hari_ini, foto | pemimpin → users |
| `training_toolboxattendance` | training | nama (tamu), perusahaan, cara (MANUAL/HP); unik per (meeting, user) | meeting, user |
| `health_medicalcheckup` | health | jenis (AWAL/BERKALA/KHUSUS), tanggal, pemeriksa, kelaikan, rekomendasi, berlaku_sampai, lampiran (rahasia) | pekerja → users |
| `health_workenvmeasurement` | health | nomor LK-, faktor, parameter, nilai, satuan, nab, arah (MAKS/MIN), pelaksana, no_laporan | |
| `environment_wastetype` | environment | kode limbah (mis. B105d), nama, kategori, satuan, masa_simpan_hari | |
| `environment_wastelog` | environment | arah MASUK/KELUAR, tanggal, jumlah, sumber, kemasan, tujuan, no_manifest | jenis → wastetype |
| `ppe_apdissue` | ppe | nomor APD-, kategori, nama_item, ukuran, jumlah, tanggal_serah, umur_pakai_bulan, alasan, diterima_pada | penerima, diserahkan_oleh → users |
| `emergency_emergencydrill` | emergency | nomor DRL-, jenis, tanggal, skenario, jumlah_peserta, jam_alarm, jam_berkumpul, target_menit, hasil, temuan | koordinator → users |
| `compliance_companyprofile` | compliance | 1 baris: nama, NIB, KBLI, alamat, jumlah TK, BPJS, pimpinan, ahli K3, SK P2K3, `anggota_p2k3` (JSON), teks kebijakan K3 | |
| `compliance_p2k3meeting` | compliance | nomor P2K3-, tanggal, tempat, `peserta` (JSON), agenda, pembahasan, `keputusan` (JSON, berisi id CAPA yang dibuat) | |
| `compliance_controlleddocument` | compliance | kode (unik), judul, jenis, elemen SMK3 1-12, revisi, tanggal_berlaku, tanggal_tinjau, file, dicabut | |

Data master awal (migrasi `compliance/0002_data_master_k3`): 5 jenis limbah B3 umum (B105d, B104d, B110d, B107d, A102d),
6 template checklist berbasis peraturan (APAR 6 & 12 bulanan, kotak P3K, instalasi listrik, forklift, perancah),
profil perusahaan kosong dengan contoh teks kebijakan K3.
