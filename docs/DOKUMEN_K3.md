# Dokumen standar K3 & dasar peraturan

Semua dokumen dibuka dari menu **Pustaka dokumen** (atau tombol *Cetak* di tiap modul), lalu dicetak / disimpan
sebagai PDF lewat dialog cetak browser (pilih *Simpan sebagai PDF*). Kop memakai data **Profil perusahaan**.

| Kode | Dokumen | Dasar peraturan | Sumber data |
|---|---|---|---|
| K3-KEB-01 | Kebijakan K3 | PP No. 50 Tahun 2012 (penetapan kebijakan, elemen 1) | Profil perusahaan |
| K3-FRM-01 | HIRADC / IBPR | PP No. 50 Tahun 2012 (perencanaan K3) | HIRADC |
| K3-FRM-02 | Job Safety Analysis | PP No. 50 Tahun 2012 (elemen 6) | JSA |
| K3-FRM-03 | Izin kerja berbahaya (PTW) | PP No. 50 Tahun 2012 (elemen 6) | PTW |
| K3-FRM-04 | Checklist inspeksi K3 | PP No. 50 Tahun 2012 (elemen 7) | Inspeksi |
| K3-FRM-05 | Kartu pemeriksaan APAR | Permenakertrans No. PER.04/MEN/1980 (pemeriksaan 6 & 12 bulanan, Ps. 11-13) | Formulir kosong |
| K3-FRM-06 | Kartu serah terima APD | Permenakertrans No. PER.08/MEN/VII/2010 | APD |
| Bentuk 3 KK2 A | Laporan kecelakaan | Permenaker No. 03/MEN/1998 (lapor tertulis ke Disnaker setempat ≤ 2 x 24 jam) | Laporan insiden |
| K3-FRM-07 | Laporan investigasi insiden | PP No. 50 Tahun 2012 (elemen 8) | Laporan insiden + CAPA |
| K3-FRM-08 | Laporan simulasi tanggap darurat | PP No. 50 Tahun 2012; Kepmenaker No. KEP.186/MEN/1999 | Simulasi darurat |
| K3-FRM-09 | Rekap pemeriksaan kesehatan TK | Permenakertrans No. PER.02/MEN/1980 | MCU (tanpa diagnosis) |
| K3-FRM-10 | Rekap pengukuran lingkungan kerja | Permenaker No. 5 Tahun 2018 | Lingkungan kerja |
| K3-FRM-11 | Logbook & neraca limbah B3 | PP No. 22 Tahun 2021 | Limbah B3 |
| K3-FRM-12 | Daftar hadir toolbox meeting | PP No. 50 Tahun 2012 (elemen 12) | Toolbox |
| K3-FRM-13 | Daftar hadir & evaluasi pelatihan | PP No. 50 Tahun 2012 (elemen 12) | Pelatihan |
| K3-FRM-14 | Notulen rapat P2K3 | Permenaker No. 13 Tahun 2025 | Rapat P2K3 |
| Lampiran Permenaker 13/2025 | Laporan pelaksanaan kegiatan P2K3 (semester) | Permenaker No. 13 Tahun 2025 Ps. 11 (ke Kadisnaker provinsi, tembusan Menteri, tiap 6 bulan) | Semua modul |
| K3-FRM-15 | Daftar induk dokumen SMK3 | PP No. 50 Tahun 2012 (elemen 4) | Dokumen SMK3 |

## Catatan penting

- **P2K3**: Permenaker No. 13 Tahun 2025 mencabut PER.04/MEN/1987. Laporan P2K3 kini **per 6 bulan** (bukan 3 bulan),
  disampaikan secara elektronik lewat sistem Kemnaker bila sudah tersedia. Format laporan di aplikasi mengikuti
  susunan lampiran (A data umum, B data K3, C kegiatan K3, D hambatan, E saran). Cocokkan kembali dengan format
  resmi terbaru sebelum dikirim.
- **Laporan kecelakaan**: isian mengikuti Lampiran I Permenaker 03/MEN/1998 (Bentuk 3 KK2 A). Bila Disnaker atau
  BPJS Ketenagakerjaan menyediakan formulir / kanal pelaporan resmi, gunakan dokumen ini sebagai bahan pengisian.
- **Limbah B3**: kode limbah bawaan (B105d oli bekas, B104d kemasan bekas B3, B110d majun bekas, B107d lampu TL,
  A102d aki/baterai bekas) berasal dari Lampiran IX PP 22/2021. **Lama simpan default 90 hari hanya titik awal** -
  sesuaikan per jenis dengan ketentuan PP 22/2021 dan persetujuan lingkungan perusahaan.
- **Template checklist APAR** mengikuti Ps. 4, 8, 11-13 Permenakertrans 04/1980 (tinggi puncak ≤ 1,2 m, jarak ≤ 15 m,
  tanda segitiga merah 125 cm, CO2 diisi ulang bila berat turun ≥ 10%).
- **Matriks risiko 5x5** (1-4 Rendah, 5-9 Sedang, 10-16 Tinggi, 20-25 Ekstrem) adalah contoh umum, bukan ketentuan
  peraturan. Ubah batasnya di `backend/apps/risk/models.py` (`RISK_LEVELS`) dan `web/src/labels.js` (`BATAS_RISIKO`).
- Kode formulir K3-FRM-xx adalah contoh. Ubah di `web/src/cetak/katalog.js`.
- Isi dokumen ada di `web/src/cetak/docs.jsx`, kerangka (kop, tanda tangan) di `web/src/cetak/PrintShell.jsx`.

Aplikasi ini membantu administrasi; kepatuhan tetap perlu diperiksa Ahli K3 perusahaan terhadap peraturan yang berlaku.
