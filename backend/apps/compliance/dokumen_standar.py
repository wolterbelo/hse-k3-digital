"""
Daftar dokumen standar SMK3 untuk mengisi daftar induk dari nol, dikelompokkan per 12 elemen
PP No. 50 Tahun 2012 (Lampiran I & II), ditambah persyaratan yang umum diminta klien EPC / konstruksi.

Dokumen masuk dengan status "Belum ada file". Setelah file / scan yang sudah disahkan diunggah
(beserta tanggal berlaku), statusnya otomatis menjadi "Berlaku". Dokumen yang tidak relevan bisa
dihapus, dan kode / judul / pemilik bisa disesuaikan dengan kebiasaan perusahaan.

Format kode:
  K3-KEB  kebijakan          K3-PDM  pedoman / manual    K3-SK   surat keputusan / organisasi
  K3-PRO  prosedur (SOP)     K3-IK   instruksi kerja     K3-FRM  formulir (sama dengan menu Cetak)
  K3-RCN  rencana / program  K3-IZN  izin, riksa uji     K3-LAP  laporan ke instansi / klien
  K3-REK  rekaman / bukti

Setiap baris: (kode, judul, jenis, elemen, pemilik, dasar_hukum, catatan isi minimal, tinjau_bulan)
tinjau_bulan dipakai sebagai saran di catatan (berapa bulan sekali ditinjau / diperpanjang).
"""
from .models import ControlledDocument

PP50 = "PP 50/2012"

DOKUMEN_STANDAR = [
    # ---------------- Elemen 1: pembangunan dan pemeliharaan komitmen ----------------
    ("K3-KEB-01", "Kebijakan K3", "KEBIJAKAN", 1, "Direktur", f"{PP50} Pasal 7; UU 1/1970",
     "Tertulis, ditandatangani pimpinan tertinggi, memuat visi, tujuan, komitmen perbaikan berkelanjutan, "
     "dan kerangka program K3; dikomunikasikan dan dipasang di tempat kerja.", 12),
    ("K3-KEB-02", "Kebijakan Bebas Alkohol, Narkoba, dan Rokok di Area Kerja", "KEBIJAKAN", 1, "Direktur",
     f"{PP50} elemen 1", "Larangan, pemeriksaan (bila ada), dan sanksi. Banyak diminta dalam prakualifikasi klien.", 12),
    ("K3-KEB-03", "Kebijakan Hak Menghentikan Pekerjaan Tidak Aman (Stop Work Authority)", "KEBIJAKAN", 1,
     "Direktur", f"{PP50} elemen 1",
     "Setiap pekerja berhak menghentikan pekerjaan yang tidak aman tanpa sanksi; alur pelaporan dan dimulainya kembali.", 12),
    ("K3-SK-01", "Struktur Organisasi K3 dan Uraian Tugas, Tanggung Jawab, Wewenang", "LAINNYA", 1,
     "Direktur / HRD", f"{PP50} elemen 1.2",
     "Bagan organisasi K3, uraian tanggung jawab K3 tiap jabatan (manajemen, pengawas, pekerja).", 12),
    ("K3-SK-02", "SK Penunjukan Ahli K3 Umum", "IZIN", 1, "Direktur / HSE", "Permenaker PER.02/MEN/1992",
     "Surat keputusan penunjukan dari Kementerian Ketenagakerjaan + sertifikat & lisensi AK3 Umum.", 36),
    ("K3-SK-03", "SK Pembentukan dan Pengesahan P2K3", "IZIN", 1, "Direktur / HSE", "Permenaker 13/2025",
     "SK pembentukan dari pimpinan, susunan pengurus, dan pengesahan dari dinas ketenagakerjaan.", 36),
    ("K3-PRO-01", "Prosedur Komunikasi, Konsultasi, dan Partisipasi K3", "PROSEDUR", 1, "HSE",
     f"{PP50} elemen 1.4", "Cara menyampaikan informasi K3 (papan, toolbox, rapat), keterlibatan pekerja, "
     "dan tanggapan atas masukan pekerja / pihak luar.", 24),
    ("K3-FRM-14", "Notulen Rapat P2K3", "FORMULIR", 1, "HSE", "Permenaker 13/2025",
     "Formulir dari menu Cetak. Rapat P2K3 minimal sekali sebulan.", 24),
    ("K3-REK-01", "Notulen Tinjauan Manajemen SMK3", "REKAMAN", 1, "Direktur / HSE", f"{PP50} Pasal 15; elemen 1.4",
     "Masukan: hasil audit, kinerja K3, insiden, perubahan peraturan; keluaran: keputusan perbaikan. Minimal setahun sekali.", 12),

    # ---------------- Elemen 2: pembuatan dan pendokumentasian rencana K3 ----------------
    ("K3-PDM-01", "Pedoman / Manual SMK3", "LAINNYA", 2, "HSE", f"{PP50} Pasal 6 & elemen 2",
     "Ruang lingkup, kebijakan, organisasi, dan ringkasan seluruh prosedur SMK3 beserta keterkaitannya.", 24),
    ("K3-PRO-02", "Prosedur Identifikasi Bahaya, Penilaian, dan Pengendalian Risiko (HIRADC)", "PROSEDUR", 2,
     "HSE", f"{PP50} elemen 2.1", "Metode penilaian (peluang x keparahan), hierarki pengendalian, kapan ditinjau ulang.", 24),
    ("K3-FRM-01", "Formulir HIRADC / IBPR", "FORMULIR", 2, "HSE", f"{PP50} elemen 2.1",
     "Formulir dari menu Cetak; isian dibuat di menu Risiko.", 24),
    ("K3-REK-02", "Dokumen HIRADC per Area / Proyek (yang sudah disetujui)", "REKAMAN", 2, "HSE / Proyek",
     f"{PP50} elemen 2.1", "Scan HIRADC bertanda tangan untuk tiap area kerja / proyek aktif.", 12),
    ("K3-PRO-03", "Prosedur Identifikasi dan Evaluasi Kepatuhan Peraturan Perundangan K3", "PROSEDUR", 2, "HSE",
     f"{PP50} elemen 2.2", "Cara memantau peraturan baru, menilai kepatuhan, dan menindaklanjuti ketidaksesuaian.", 24),
    ("K3-REK-03", "Daftar Peraturan Perundangan K3 dan Evaluasi Kepatuhan", "REKAMAN", 2, "HSE",
     f"{PP50} elemen 2.2", "Daftar UU/PP/Permenaker yang berlaku untuk perusahaan + hasil evaluasi kepatuhan.", 12),
    ("K3-RCN-01", "Rencana K3 Tahunan (Sasaran, Program, Indikator, Anggaran)", "RENCANA", 2, "HSE / Direktur",
     f"{PP50} Pasal 9; elemen 2.3", "Sasaran terukur, program, penanggung jawab, jadwal, indikator kinerja, dan anggaran K3.", 12),
    ("K3-RCN-02", "Rencana Keselamatan Konstruksi (RKK) / HSE Plan Proyek", "RENCANA", 2, "Proyek / HSE",
     "Permen PUPR 10/2021 (SMKK); persyaratan klien",
     "Dibuat per proyek: organisasi proyek, identifikasi bahaya, rencana tindakan, sasaran, dan biaya K3 proyek.", 12),

    # ---------------- Elemen 3: pengendalian perancangan dan peninjauan kontrak ----------------
    ("K3-PRO-04", "Prosedur Manajemen Perubahan dan Pengendalian Perancangan (MOC)", "PROSEDUR", 3,
     "Engineering / HSE", f"{PP50} elemen 3.1",
     "Penilaian risiko sebelum perubahan desain, peralatan, proses, atau personel kunci; persetujuan dan verifikasi.", 24),
    ("K3-PRO-05", "Prosedur Peninjauan Kontrak dan Pengelolaan K3 Subkontraktor", "PROSEDUR", 3,
     "Proyek / Pengadaan", f"{PP50} elemen 3.2",
     "Identifikasi persyaratan K3 di kontrak/tender, prakualifikasi, pengawasan, dan evaluasi subkontraktor (pola CSMS).", 24),
    ("K3-FRM-18", "Formulir Prakualifikasi K3 Subkontraktor / Vendor Jasa", "FORMULIR", 3, "Pengadaan / HSE",
     f"{PP50} elemen 3.2", "Kuesioner kebijakan, statistik kecelakaan, personel bersertifikat, peralatan berizin.", 24),
    ("K3-REK-04", "Rekaman Evaluasi Kinerja K3 Subkontraktor", "REKAMAN", 3, "Proyek / HSE", f"{PP50} elemen 3.2",
     "Penilaian selama dan setelah pekerjaan; dasar daftar subkontraktor terpilih.", 12),

    # ---------------- Elemen 4: pengendalian dokumen ----------------
    ("K3-PRO-06", "Prosedur Pengendalian Dokumen dan Rekaman", "PROSEDUR", 4, "HSE", f"{PP50} elemen 4",
     "Penomoran, persetujuan, distribusi salinan terkendali, revisi, penarikan dokumen tidak berlaku, masa simpan rekaman.", 24),
    ("K3-FRM-15", "Daftar Induk Dokumen SMK3", "FORMULIR", 4, "HSE", f"{PP50} elemen 4",
     "Dicetak dari menu Cetak; datanya adalah daftar ini.", 12),
    ("K3-FRM-16", "Lembar Pengendalian dan Riwayat Perubahan Dokumen", "FORMULIR", 4, "HSE", f"{PP50} elemen 4.2",
     "Dicetak per dokumen dari menu Dokumen SMK3 (tombol Cetak di baris dokumen).", 24),

    # ---------------- Elemen 5: pembelian dan pengendalian produk ----------------
    ("K3-PRO-07", "Prosedur Pembelian Barang dan Jasa dengan Persyaratan K3", "PROSEDUR", 5, "Pengadaan",
     f"{PP50} elemen 5", "Spesifikasi K3 di permintaan pembelian, verifikasi saat barang diterima (SDS, sertifikat, "
     "label), dan persetujuan HSE untuk barang berisiko.", 24),
    ("K3-REK-05", "Daftar Pemasok Terpilih (Approved Vendor List)", "REKAMAN", 5, "Pengadaan", f"{PP50} elemen 5.2",
     "Pemasok yang sudah dievaluasi termasuk aspek K3 produknya.", 12),

    # ---------------- Elemen 6: keamanan bekerja berdasarkan SMK3 ----------------
    ("K3-PRO-08", "Prosedur Izin Kerja Berbahaya (Permit to Work)", "PROSEDUR", 6, "HSE", f"{PP50} elemen 6.1",
     "Jenis pekerjaan yang wajib izin, alur pengajuan-persetujuan-penutupan, masa berlaku, dan serah terima.", 24),
    ("K3-FRM-03", "Formulir Izin Kerja Berbahaya (PTW)", "FORMULIR", 6, "HSE", f"{PP50} elemen 6.1",
     "Formulir dari menu Cetak; data dari menu PTW.", 24),
    ("K3-PRO-09", "Prosedur Isolasi Energi (Lock Out Tag Out)", "PROSEDUR", 6, "HSE / Maintenance",
     "Permenaker 12/2015; Permenaker 38/2016", "Identifikasi sumber energi, langkah isolasi, verifikasi energi nol, "
     "satu gembok satu orang, pelepasan isolasi.", 24),
    ("K3-FRM-17", "Sertifikat Isolasi Energi (LOTO)", "FORMULIR", 6, "HSE", "Permenaker 12/2015",
     "Formulir dari menu Cetak (tombol Cetak LOTO di PTW).", 24),
    ("K3-FRM-02", "Formulir Analisis Keselamatan Pekerjaan (JSA)", "FORMULIR", 6, "HSE", f"{PP50} elemen 6.1",
     "Formulir dari menu Cetak; isian dibuat di menu Risiko atau aplikasi HP.", 24),
    ("K3-PRO-10", "Prosedur Bekerja di Ketinggian", "PROSEDUR", 6, "HSE", "Permenaker 9/2016",
     "Perencanaan, izin, sistem proteksi jatuh, perancah, tangga, inspeksi alat, rencana penyelamatan.", 24),
    ("K3-PRO-11", "Prosedur Memasuki Ruang Terbatas", "PROSEDUR", 6, "HSE",
     "Kepdirjen PPK No. KEP.113/DJPPK/IX/2006",
     "Identifikasi ruang terbatas, uji gas, ventilasi, petugas jaga, izin masuk, dan rencana penyelamatan.", 24),
    ("K3-PRO-12", "Prosedur Pekerjaan Panas (Pengelasan, Pemotongan, Gerinda)", "PROSEDUR", 6, "HSE",
     "Kepmenaker 186/1999; Permenaker 38/2016", "Izin kerja panas, pembersihan bahan mudah terbakar, APAR siaga, "
     "penjaga api (fire watch), pemeriksaan setelah pekerjaan.", 24),
    ("K3-PRO-13", "Prosedur K3 Listrik", "PROSEDUR", 6, "HSE / Elektrikal", "Permenaker 12/2015",
     "Pekerjaan instalasi & pemeliharaan listrik, kompetensi personel, alat ukur & APD listrik, uji bebas tegangan.", 24),
    ("K3-PRO-14", "Prosedur Pengangkatan dan Pengoperasian Pesawat Angkat-Angkut", "PROSEDUR", 6, "HSE / Proyek",
     "Permenaker 8/2020", "Rencana angkat (lifting plan), operator & rigger bersertifikat, pemeriksaan alat bantu angkat, "
     "area terlarang.", 24),
    ("K3-PRO-15", "Prosedur Pekerjaan Galian", "PROSEDUR", 6, "Proyek / HSE", "Permenakertrans PER.01/MEN/1980",
     "Pengecekan utilitas bawah tanah, penahan dinding galian, akses keluar-masuk, barikade.", 24),
    ("K3-IK-01", "Instruksi Kerja Pemasangan dan Penggunaan Perancah", "IK", 6, "Proyek / HSE",
     "Permenaker 9/2016; Permenakertrans PER.01/MEN/1980", "Langkah pemasangan, inspeksi, penandaan (tag), dan pembongkaran.", 24),
    ("K3-IK-02", "Instruksi Kerja Pengoperasian Peralatan Kerja (gerinda, mesin las, genset, kompresor)", "IK", 6,
     "Workshop / Proyek", "Permenaker 38/2016", "Satu IK per peralatan: pemeriksaan sebelum pakai, langkah operasi, APD, larangan.", 24),
    ("K3-PRO-16", "Prosedur Pemilihan, Penggunaan, dan Pemeliharaan APD", "PROSEDUR", 6, "HSE",
     "Permenakertrans PER.08/MEN/VII/2010", "Matriks APD per pekerjaan, standar APD, penggantian, dan pencatatan serah terima.", 24),
    ("K3-FRM-06", "Kartu Serah Terima APD", "FORMULIR", 6, "HSE / Gudang", "Permenakertrans PER.08/MEN/VII/2010",
     "Formulir dari menu Cetak; data dari menu APD.", 24),
    ("K3-PRO-17", "Prosedur Pemeliharaan, Perbaikan, dan Perubahan Sarana Produksi / Peralatan", "PROSEDUR", 6,
     "Maintenance", f"{PP50} elemen 6.5", "Jadwal pemeliharaan, pencatatan, pengendalian peralatan rusak (tag keluar operasi).", 24),
    ("K3-RCN-03", "Rencana Tanggap Darurat (Emergency Response Plan)", "RENCANA", 6, "HSE",
     f"{PP50} elemen 6.7; Kepmenaker 186/1999", "Skenario darurat, organisasi & nomor penting, jalur evakuasi, "
     "titik kumpul, peralatan darurat, jadwal simulasi.", 12),
    ("K3-SK-04", "SK Tim Tanggap Darurat dan Regu Penanggulangan Kebakaran", "LAINNYA", 6, "Direktur / HSE",
     "Kepmenaker 186/1999", "Susunan tim per shift / lokasi dan tugasnya.", 12),
    ("K3-FRM-08", "Laporan Simulasi Tanggap Darurat", "FORMULIR", 6, "HSE", f"{PP50} elemen 6.7",
     "Formulir dari menu Cetak; simulasi minimal setahun sekali.", 24),
    ("K3-PRO-18", "Prosedur Pertolongan Pertama pada Kecelakaan (P3K)", "PROSEDUR", 6, "HSE",
     "Permenakertrans PER.15/MEN/VIII/2008", "Petugas P3K bersertifikat, jumlah & isi kotak P3K, alur rujukan.", 24),
    ("K3-REK-06", "Daftar Petugas P3K dan Pemeriksaan Isi Kotak P3K", "REKAMAN", 6, "HSE",
     "Permenakertrans PER.15/MEN/VIII/2008", "Nama petugas, nomor lisensi, dan checklist isi kotak per lokasi.", 6),
    ("K3-REK-07", "Denah Jalur Evakuasi, Titik Kumpul, dan Rambu K3", "REKAMAN", 6, "HSE", f"{PP50} elemen 6.7",
     "Denah terpasang di setiap lantai / lokasi proyek.", 12),

    # ---------------- Elemen 7: standar pemantauan ----------------
    ("K3-PRO-19", "Prosedur Inspeksi K3 Tempat Kerja", "PROSEDUR", 7, "HSE", f"{PP50} elemen 7.1",
     "Jenis & frekuensi inspeksi, pemeriksa, checklist, tindak lanjut temuan (CAPA).", 24),
    ("K3-FRM-04", "Checklist Inspeksi K3", "FORMULIR", 7, "HSE", f"{PP50} elemen 7.1",
     "Formulir dari menu Cetak; template checklist diatur di aplikasi.", 24),
    ("K3-FRM-05", "Kartu Pemeriksaan APAR", "FORMULIR", 7, "HSE", "Permenakertrans PER.04/MEN/1980",
     "Digantung di setiap APAR; pemeriksaan bulanan.", 24),
    ("K3-PRO-20", "Prosedur Pemeriksaan, Pengujian, dan Kalibrasi Peralatan", "PROSEDUR", 7, "Maintenance / HSE",
     f"{PP50} elemen 7.2", "Daftar peralatan wajib riksa uji / kalibrasi, jadwal, PJK3 / lab, penandaan status.", 24),
    ("K3-IZN-01", "Suket Riksa Uji Pesawat Angkat dan Angkut (crane, forklift, chain block, alat bantu angkat)", "IZIN",
     7, "Maintenance / HSE", "Permenaker 8/2020", "Satu baris per alat bila perlu; perpanjangan tahunan oleh PJK3 / pengawas.", 12),
    ("K3-IZN-02", "Suket Riksa Uji Pesawat Tenaga dan Produksi (genset, kompresor, mesin)", "IZIN", 7,
     "Maintenance / HSE", "Permenaker 38/2016", "Perpanjangan berkala sesuai jenis pesawat.", 12),
    ("K3-IZN-03", "Suket Riksa Uji Bejana Tekanan (tabung kompresor, tabung gas)", "IZIN", 7, "Maintenance / HSE",
     "Permenaker 37/2016", "Termasuk uji hidrostatik sesuai jadwal.", 12),
    ("K3-IZN-04", "Suket Riksa Uji Instalasi Listrik", "IZIN", 7, "Elektrikal / HSE", "Permenaker 12/2015",
     "Pemeriksaan dan pengujian instalasi listrik secara berkala.", 12),
    ("K3-IZN-05", "Suket Riksa Uji Instalasi Penyalur Petir", "IZIN", 7, "Elektrikal / HSE", "Permenaker 31/2015",
     "Pengukuran tahanan pembumian secara berkala.", 12),
    ("K3-IZN-06", "Suket Riksa Uji Instalasi Proteksi Kebakaran (APAR, hidran, alarm)", "IZIN", 7, "HSE",
     "Permenakertrans PER.04/MEN/1980; Permenaker 02/MEN/1983", "Termasuk pengisian ulang APAR.", 12),
    ("K3-REK-08", "Sertifikat Kalibrasi Alat Ukur dan Alat Uji (multimeter, insulation tester, gas detector, dll.)",
     "REKAMAN", 7, "Maintenance / HSE", f"{PP50} elemen 7.2", "Satu sertifikat per alat; tanggal tinjau = jatuh tempo kalibrasi.", 12),
    ("K3-PRO-21", "Prosedur Pemantauan Lingkungan Kerja", "PROSEDUR", 7, "HSE", "Permenaker 5/2018",
     "Faktor fisika, kimia, biologi, ergonomi, psikologi; titik ukur, frekuensi, dan nilai ambang batas.", 24),
    ("K3-LAP-01", "Laporan Pengukuran Lingkungan Kerja oleh PJK3 / Laboratorium", "LAPORAN", 7, "HSE",
     "Permenaker 5/2018", "Hasil pengukuran (kebisingan, pencahayaan, iklim kerja, debu, dll.) dan rekomendasinya.", 12),
    ("K3-FRM-10", "Rekapitulasi Pengukuran Lingkungan Kerja", "FORMULIR", 7, "HSE", "Permenaker 5/2018",
     "Formulir dari menu Cetak.", 24),
    ("K3-PRO-22", "Prosedur Pemeriksaan Kesehatan Tenaga Kerja", "PROSEDUR", 7, "HRD / HSE",
     "Permenakertrans PER.02/MEN/1980", "Pemeriksaan sebelum bekerja, berkala, dan khusus; kerahasiaan data medis.", 24),
    ("K3-LAP-02", "Laporan Hasil Pemeriksaan Kesehatan (MCU) Tenaga Kerja", "LAPORAN", 7, "HRD / HSE",
     "Permenakertrans PER.02/MEN/1980", "Rekap kelaikan kerja; data medis pribadi disimpan rahasia.", 12),
    ("K3-FRM-09", "Rekapitulasi Pemeriksaan Kesehatan Tenaga Kerja", "FORMULIR", 7, "HRD / HSE",
     "Permenakertrans PER.02/MEN/1980", "Formulir dari menu Cetak.", 24),

    # ---------------- Elemen 8: pelaporan dan perbaikan kekurangan ----------------
    ("K3-PRO-23", "Prosedur Pelaporan dan Investigasi Kecelakaan, Insiden, dan Bahaya", "PROSEDUR", 8, "HSE",
     f"{PP50} elemen 8; Permenaker 03/MEN/1998", "Alur pelaporan internal, batas waktu lapor ke dinas (2x24 jam), "
     "tim & metode investigasi akar masalah.", 24),
    ("K3-FRM-07", "Laporan Investigasi Insiden", "FORMULIR", 8, "HSE", f"{PP50} elemen 8.3",
     "Formulir dari menu Cetak; data dari menu Insiden.", 24),
    ("Bentuk 3 KK2 A", "Laporan Kecelakaan (ke Dinas Ketenagakerjaan)", "FORMULIR", 8, "HSE / HRD",
     "Permenaker 03/MEN/1998", "Formulir dari menu Cetak; dikirim paling lambat 2x24 jam.", 24),
    ("K3-PRO-24", "Prosedur Tindakan Perbaikan dan Pencegahan (CAPA)", "PROSEDUR", 8, "HSE", f"{PP50} elemen 8.4",
     "Penetapan PIC & tenggat, bukti penyelesaian, verifikasi efektivitas.", 24),
    ("K3-REK-09", "Rekaman Laporan Kecelakaan ke Dinas Ketenagakerjaan dan BPJS Ketenagakerjaan", "REKAMAN", 8,
     "HSE / HRD", "Permenaker 03/MEN/1998", "Bukti kirim / tanda terima setiap laporan kecelakaan.", 12),

    # ---------------- Elemen 9: pengelolaan material dan perpindahannya ----------------
    ("K3-PRO-25", "Prosedur Penanganan Material Secara Manual dan Mekanis", "PROSEDUR", 9, "Gudang / Proyek",
     f"{PP50} elemen 9.1; Permenaker 5/2018", "Batas angkat manual, teknik mengangkat, alat bantu, jalur material.", 24),
    ("K3-PRO-26", "Prosedur Penyimpanan dan Penanganan Bahan Kimia Berbahaya", "PROSEDUR", 9, "Gudang / HSE",
     "Kepmenaker 187/1999", "Penyimpanan terpisah, label, SDS di lokasi, penanganan tumpahan, APD.", 24),
    ("K3-REK-10", "Daftar Bahan Kimia Berbahaya dan Lembar Data Keselamatan (SDS)", "REKAMAN", 9, "Gudang / HSE",
     "Kepmenaker 187/1999", "Daftar nama bahan, lokasi, jumlah maksimum, dan SDS terbaru tiap bahan.", 12),
    ("K3-PRO-27", "Prosedur Pengelolaan Limbah B3", "PROSEDUR", 9, "HSE", "PP 22/2021; PermenLHK 6/2021",
     "Identifikasi, pengemasan, label & simbol, penyimpanan di TPS, masa simpan, penyerahan ke pihak berizin.", 24),
    ("K3-FRM-11", "Logbook dan Neraca Limbah B3", "FORMULIR", 9, "HSE", "PermenLHK 6/2021",
     "Formulir dari menu Cetak; data dari menu Limbah B3.", 24),
    ("K3-IZN-07", "Persetujuan Teknis / Rincian Teknis Penyimpanan Limbah B3 (TPS)", "IZIN", 9, "HSE",
     "PP 22/2021; PermenLHK 6/2021", "Hapus baris ini bila perusahaan tidak mengoperasikan TPS limbah B3 sendiri.", 60),

    # ---------------- Elemen 10: pengumpulan dan penggunaan data ----------------
    ("K3-PRO-28", "Prosedur Pengumpulan, Pencatatan, dan Analisis Data K3", "PROSEDUR", 10, "HSE", f"{PP50} elemen 10",
     "Data yang dikumpulkan (jam kerja, insiden, inspeksi), perhitungan LTIFR / severity rate, pelaporan ke manajemen.", 24),
    ("K3-LAP-03", "Laporan Statistik dan Kinerja K3 Bulanan", "LAPORAN", 10, "HSE", f"{PP50} elemen 10.2",
     "Diambil dari dashboard aplikasi; disampaikan ke manajemen / klien proyek.", 12),
    ("K3-LAP-04", "Laporan Pelaksanaan Kegiatan P2K3 ke Dinas Ketenagakerjaan", "LAPORAN", 10, "HSE",
     "Permenaker 13/2025", "Formulir dari menu Cetak (Laporan P2K3).", 6),

    # ---------------- Elemen 11: pemeriksaan (audit) SMK3 ----------------
    ("K3-PRO-29", "Prosedur Audit Internal SMK3", "PROSEDUR", 11, "HSE", f"{PP50} Pasal 15-16; elemen 11",
     "Kualifikasi auditor, perencanaan, pelaksanaan, pelaporan, dan tindak lanjut temuan.", 24),
    ("K3-RCN-04", "Program dan Jadwal Audit Internal SMK3", "RENCANA", 11, "HSE", f"{PP50} elemen 11",
     "Cakupan per elemen / area dan jadwal dalam setahun.", 12),
    ("K3-REK-11", "Laporan Audit Internal SMK3 dan Tindak Lanjut", "REKAMAN", 11, "HSE", f"{PP50} elemen 11",
     "Temuan, kategori, tindakan perbaikan, dan status penutupan.", 12),
    ("K3-IZN-08", "Sertifikat dan Laporan Audit Eksternal SMK3", "IZIN", 11, "Direktur / HSE",
     f"{PP50} Pasal 16-18; Permenaker 26/2014", "Sertifikat penilaian penerapan SMK3 oleh lembaga audit; berlaku 3 tahun.", 36),

    # ---------------- Elemen 12: pengembangan keterampilan dan kemampuan ----------------
    ("K3-PRO-30", "Prosedur Identifikasi Kebutuhan dan Pelaksanaan Pelatihan K3", "PROSEDUR", 12, "HRD / HSE",
     f"{PP50} elemen 12", "Analisis kebutuhan, pelaksanaan, evaluasi efektivitas, dan rekaman pelatihan.", 24),
    ("K3-RCN-05", "Matriks Kebutuhan dan Rencana Pelatihan K3 Tahunan", "RENCANA", 12, "HRD / HSE",
     f"{PP50} elemen 12.1", "Kompetensi wajib per jabatan (AK3, SIO, P3K, damkar, listrik, ketinggian) dan jadwalnya.", 12),
    ("K3-PRO-31", "Prosedur dan Materi Safety Induction", "PROSEDUR", 12, "HSE", f"{PP50} elemen 12.2",
     "Wajib untuk pekerja baru, subkontraktor, dan tamu sebelum masuk area kerja.", 24),
    ("K3-FRM-13", "Daftar Hadir dan Evaluasi Pelatihan / Safety Induction", "FORMULIR", 12, "HSE", f"{PP50} elemen 12",
     "Formulir dari menu Cetak; data dari menu Pelatihan.", 24),
    ("K3-FRM-12", "Daftar Hadir Toolbox Meeting", "FORMULIR", 12, "HSE", f"{PP50} elemen 12",
     "Formulir dari menu Cetak; data dari menu Toolbox.", 24),
    ("K3-REK-12", "Daftar Personel Bersertifikat K3 (AK3, SIO, P3K, damkar, listrik, ketinggian)", "REKAMAN", 12,
     "HRD / HSE", f"{PP50} elemen 12.3", "Diambil dari menu Kompetensi; lampirkan scan sertifikat tiap personel di sana.", 12),
]


def isi_dokumen_standar(elemen=None):
    """
    Tambahkan dokumen standar yang belum ada (berdasarkan kode). Tidak menimpa dokumen yang sudah ada.
    Mengembalikan (dibuat, dilewati).
    """
    sudah = set(ControlledDocument.objects.values_list("kode", flat=True))
    baru = []
    for kode, judul, jenis, el, pemilik, dasar, isi, bulan in DOKUMEN_STANDAR:
        if elemen and el != elemen:
            continue
        if kode in sudah:
            continue
        saran = f"Tinjau / perpanjang tiap {bulan} bulan." if bulan else ""
        baru.append(ControlledDocument(
            kode=kode, judul=judul, jenis=jenis, elemen=el, pemilik=pemilik, dasar_hukum=dasar[:200],
            catatan=f"Isi minimal: {isi} {saran}".strip(),
        ))
    ControlledDocument.objects.bulk_create(baru)
    total = sum(1 for d in DOKUMEN_STANDAR if not elemen or d[3] == elemen)
    return len(baru), total - len(baru)
