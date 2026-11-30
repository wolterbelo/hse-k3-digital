# Daftar Endpoint API

Base URL development: `http://localhost:8000/api`. Semua endpoint (kecuali login & IoT ingest) butuh header
`Authorization: Bearer <access_token>`.

Tip: buka endpoint mana pun di browser saat sudah login ke `/admin` untuk melihat halaman API interaktif
bawaan Django REST Framework.

## Autentikasi
| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/auth/login/` | `{"username","password"}` → `access`, `refresh`, `user` |
| POST | `/auth/refresh/` | `{"refresh"}` → `access` baru |
| GET/PATCH | `/auth/me/` | profil sendiri; PATCH `no_hp`, `fcm_token` |

## Laporan insiden
| Method | Endpoint | Siapa | Keterangan |
|---|---|---|---|
| GET | `/incidents/` | semua (pekerja: milik sendiri) | filter `?status=`, `?status__in=A,B`, `?kategori=`, `?search=` |
| POST | `/incidents/` | semua | lapor baru (boleh kirim `id` UUID sendiri) |
| GET/PATCH | `/incidents/{id}/` | | pelapor hanya bisa edit selama status `DILAPORKAN` |
| POST | `/incidents/{id}/verifikasi/` | HSE | `{"status","catatan","kategori","tingkat_keparahan","hari_hilang","akar_masalah"}` |
| POST | `/incidents/{id}/foto/` | | multipart, field `file` (boleh banyak) |

## Permit to Work
| Method | Endpoint | Siapa |
|---|---|---|
| GET/POST | `/ptw/` | semua |
| POST | `/ptw/{id}/setujui/` | Pengawas (tahap 1), HSE Officer (tahap 2) |
| POST | `/ptw/{id}/tolak/` | sama dengan di atas, `{"catatan"}` |
| POST | `/ptw/{id}/tutup/` | pemohon / HSE, hanya PTW `AKTIF` |
| POST | `/ptw/{id}/batalkan/` | pemohon |

## Inspeksi
| Method | Endpoint | Siapa |
|---|---|---|
| GET | `/checklist-templates/` | semua |
| POST/PATCH | `/checklist-templates/` | HSE |
| GET | `/inspections/` | semua |
| POST | `/inspections/` | HSE/Pengawas — skor & CAPA otomatis |
| POST | `/inspections/{id}/foto/` | HSE |

## CAPA
| Method | Endpoint | Siapa |
|---|---|---|
| GET | `/capa/` (`?terlambat=1`, `?incident=`, `?status=`) | semua (pekerja: yang ditugaskan) |
| POST | `/capa/` | HSE |
| POST | `/capa/{id}/mulai/` | PIC / HSE |
| POST | `/capa/{id}/selesai/` | PIC / HSE, `catatan` + file `bukti` opsional |
| POST | `/capa/{id}/verifikasi/` | HSE, `{"diterima": true/false, "catatan"}` |

## Darurat (SOS)
| Method | Endpoint | Siapa |
|---|---|---|
| POST | `/sos/` | semua — `{"jenis","pesan","latitude","longitude","lokasi"}` |
| GET | `/sos/aktif/` | HSE/manajemen |
| POST | `/sos/{id}/tangani/` | HSE/Pengawas |
| POST | `/sos/{id}/selesai/` | HSE/Pengawas, `{"false_alarm": false, "catatan"}` |

## Offline sync (dipakai aplikasi mobile)
| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/sync/push/` | `{"incidents":[...], "ptw":[...], "inspections":[...], "sos":[...], "jsa":[...]}` — setiap item wajib `id` UUID. Respon per item: `created` / `exists` / `error` |
| GET | `/sync/pull/?since=<server_time>` | data yang berubah sejak waktu tsb + `server_time` baru |

## IoT
```bash
curl -X POST http://localhost:8000/api/iot/ingest/ \
  -H "X-Device-Key: <api_key dari seed_demo atau admin>" \
  -H "Content-Type: application/json" \
  -d '{"device_id":"GAS-IPAL-01","readings":[{"parameter":"H2S","nilai":12.5}]}'
```
Respon berisi status tiap bacaan dan `sos_id` bila memicu alarm.

## Lainnya
| Endpoint | Keterangan |
|---|---|
| `GET /dashboard/summary/?tahun=2026` | KPI, tren bulanan, per kategori, top lokasi (HSE/manajemen) |
| `/man-hours/` | CRUD jam kerja bulanan |
| `/notifications/`, `/notifications/unread_count/`, `/notifications/mark_all_read/` | lonceng notifikasi |
| `/users/`, `/sertifikasi/` | data pengguna & sertifikat K3 |
| `/iot/devices/`, `/iot/readings/` | perangkat & riwayat bacaan sensor |

## Modul tambahan K3
Semua endpoint: user login boleh membaca (kecuali dibatasi), Pengawas / HSE Officer / Admin boleh menulis.

| Method | Endpoint | Keterangan |
|---|---|---|
| CRUD | `/hiradc/` | HIRADC, `items` = daftar baris `{kegiatan, kondisi, bahaya, risiko, peluang 1-5, keparahan 1-5, pengendalian, rekomendasi, hierarki, peluang_sisa, keparahan_sisa, pic, regulasi}`. Skor & tingkat dihitung server |
| POST | `/hiradc/{id}/setujui/` | HSE Officer / Admin. Mengubah isi setelah disetujui = kembali DRAFT |
| GET | `/hiradc/matriks/` | definisi matriks risiko 5x5 |
| CRUD + POST setujui | `/jsa/`, `/jsa/{id}/setujui/` | JSA, `langkah` = `[{langkah, bahaya, pengendalian, pic}]`. Semua pengguna login boleh membuat (status DRAFT, HSE Officer dinotifikasi); pembuat boleh ubah/hapus selama DRAFT; tim HSE boleh ubah semua; setujui hanya HSE Officer/Admin. Field `bisa_ubah` = izin pengguna saat ini |
| CRUD | `/pelatihan/` | pelatihan / induction, `peserta` = `[{user` atau `nama, perusahaan, hadir, nilai_pre, nilai_post}]` (daftar diganti penuh setiap simpan). Pekerja hanya melihat pelatihan yang ia ikuti |
| CRUD | `/toolbox/` | toolbox meeting + `peserta` |
| GET | `/toolbox/hari-ini/` | meeting 24 jam terakhir (+ `saya_hadir`) |
| POST | `/toolbox/{id}/hadir/` | pekerja konfirmasi hadir sendiri (maks. 24 jam) |
| CRUD | `/mcu/` | pemeriksaan kesehatan. Ditulis HSE Officer / Admin; dibaca HSE Officer / Admin / pekerja ybs. saja |
| CRUD | `/lingkungan-kerja/` | pengukuran lingkungan kerja, `memenuhi` dihitung dari `nilai`, `nab`, `arah` (MAKS/MIN) |
| CRUD | `/limbah/jenis/` | jenis limbah B3 (kode, satuan, `masa_simpan_hari`) |
| CRUD | `/limbah/log/` | logbook MASUK / KELUAR (`?tanggal__gte=&tanggal__lte=`) |
| GET | `/limbah/log/neraca/?sampai=YYYY-MM-DD` | neraca per jenis + batas simpan (FIFO) |
| CRUD | `/apd/` | serah terima APD |
| POST | `/apd/{id}/terima/` | konfirmasi penerimaan oleh penerima |
| CRUD | `/drill/` | simulasi tanggap darurat, `durasi_evakuasi_menit` dihitung |
| CRUD | `/p2k3/` | notulen rapat P2K3 (hanya HSE / manajemen yang melihat) |
| POST | `/p2k3/{id}/buat-capa/` | keputusan yang punya `pic` dijadikan CAPA (sekali saja) |
| GET | `/p2k3/laporan/?tahun=2026&semester=2` | data laporan pelaksanaan P2K3 semester (format Permenaker 13/2025 bagian A-E) |
| CRUD | `/dokumen-smk3/` | daftar induk dokumen SMK3 |
| GET | `/dokumen-smk3/kesiapan/` | jumlah dokumen per 12 elemen audit SMK3 |
| (otomatis) | `/dokumen-smk3/` | field `distribusi`, `riwayat` (read-only, tiap perubahan + file versi lama), `ringkasan_perubahan` (write-only; wajib bila revisi naik, revisi tidak boleh turun) |
| GET / PUT | `/profil-perusahaan/` | data kop & P2K3 (PUT hanya tim HSE) |
| POST / DELETE | `/profil-perusahaan/logo/` | unggah (multipart field `logo`, PNG/JPG/WEBP ≤ 2 MB) atau hapus logo kop dokumen; hanya tim HSE. `logo_url` muncul di GET profil |
| GET | `/dashboard/kepatuhan/` | angka jatuh tempo: sertifikat, MCU, APD, limbah, dokumen, risiko tinggi |
| GET | `/sertifikasi/?jatuh_tempo=1` | sertifikat habis / habis ≤ 60 hari |

Semua daftar mendukung `?page_size=` sampai 500.


## Push notification & SOS ke HP tim tanggap darurat
| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/auth/push-token/` | `{"token": "<FCM token>"}` daftarkan HP ke akun yang login (token dilepas dari akun lain) |
| DELETE | `/auth/push-token/` | lepas pendaftaran (saat keluar) |
| POST | `/auth/push-token/tes/` | kirim notifikasi uji ke HP sendiri, `{"darurat": true}` memakai kanal SOS |

SOS dikirim ke HSE Officer, Pengawas, Manajemen, Admin (kecuali pelapor) lewat semua kanal di `NOTIF_CHANNELS`.
Push SOS memakai pesan data FCM yang ditampilkan aplikasi sebagai alarm berulang di kanal `sos_alarm` (berbunyi sampai diketuk, "Matikan alarm", atau SOS ditangani). `python manage.py eskalasi_sos` (tiap menit)
mengirim ulang SOS yang masih AKTIF setiap `SOS_ESKALASI_MENIT` menit, maksimal `SOS_ESKALASI_MAKS` kali.
Saat seseorang menekan Tangani, tim lain menerima kabar "SOS ditangani".
