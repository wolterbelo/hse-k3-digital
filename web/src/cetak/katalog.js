// Daftar dokumen standar K3 yang bisa dicetak / disimpan sebagai PDF.
// kode     : nomor formulir internal (ubah sesuai sistem penomoran dokumen perusahaan Anda)
// dasar    : peraturan yang menjadi acuan isi formulir
// modul    : halaman aplikasi tempat data diisi (formulir terisi otomatis dari data tersebut)
// kosong   : bisa dicetak sebagai formulir kosong untuk diisi tangan
export const GRUP = ["Kebijakan & perencanaan", "Pelaksanaan & pengendalian", "Kecelakaan & tanggap darurat",
  "Kesehatan & lingkungan", "Kompetensi", "P2K3 & sistem dokumen"];

export const DOKUMEN = [
  {
    id: "kebijakan", grup: GRUP[0], kode: "K3-KEB-01", judul: "Kebijakan K3",
    dasar: "PP No. 50 Tahun 2012 - penetapan kebijakan K3 (elemen 1)",
    ket: "Ditandatangani pimpinan tertinggi, dipasang di tempat kerja. Teks diambil dari Profil perusahaan.",
    kosong: true, tunggal: true,
  },
  {
    id: "hiradc", grup: GRUP[0], kode: "K3-FRM-01", judul: "Identifikasi Bahaya, Penilaian dan Pengendalian Risiko (HIRADC / IBPR)",
    dasar: "PP No. 50 Tahun 2012 - perencanaan K3 berdasarkan identifikasi bahaya & penilaian risiko",
    endpoint: "/hiradc/", modul: "/hiradc", kosong: true, lanskap: true,
  },
  {
    id: "jsa", grup: GRUP[1], kode: "K3-FRM-02", judul: "Analisis Keselamatan Pekerjaan (Job Safety Analysis)",
    dasar: "PP No. 50 Tahun 2012 - keamanan bekerja berdasarkan SMK3 (elemen 6)",
    endpoint: "/jsa/", modul: "/jsa", kosong: true,
  },
  {
    id: "ptw", grup: GRUP[1], kode: "K3-FRM-03", judul: "Izin Kerja Berbahaya (Permit to Work)",
    dasar: "PP No. 50 Tahun 2012 - sistem izin kerja (elemen 6)",
    endpoint: "/ptw/", modul: "/ptw", kosong: true,
  },
  {
    id: "loto", grup: GRUP[1], kode: "K3-FRM-17", judul: "Sertifikat Isolasi Energi (Lock Out Tag Out / LOTO)",
    dasar: "PP No. 50 Tahun 2012 elemen 6 (keamanan bekerja); Permenaker No. 12 Tahun 2015 (K3 listrik); Permenaker No. 38 Tahun 2016 (K3 pesawat tenaga dan produksi); praktik acuan OSHA 29 CFR 1910.147",
    endpoint: "/ptw/", modul: "/ptw", kosong: true,
    ket: "Isolasi mekanikal & elektrikal, pengaktifan dan pembatalan isolasi oleh isolation authority & area authority. Dicetak dari PTW (data terisi) atau kosong.",
  },
  {
    id: "inspeksi", grup: GRUP[1], kode: "K3-FRM-04", judul: "Checklist Inspeksi K3",
    dasar: "PP No. 50 Tahun 2012 - standar pemantauan (elemen 7)",
    endpoint: "/inspections/", modul: "/inspeksi", kosong: true,
  },
  {
    id: "kartu-apar", grup: GRUP[1], kode: "K3-FRM-05", judul: "Kartu Pemeriksaan Alat Pemadam Api Ringan (APAR)",
    dasar: "Permenakertrans No. PER.04/MEN/1980 - pemeriksaan 6 bulanan (Ps. 12) dan 12 bulanan (Ps. 13)",
    ket: "Formulir kosong untuk digantung pada setiap APAR.", kosong: true, tunggal: true,
  },
  {
    id: "apd", grup: GRUP[1], kode: "K3-FRM-06", judul: "Kartu Serah Terima Alat Pelindung Diri",
    dasar: "Permenakertrans No. PER.08/MEN/VII/2010 tentang APD",
    endpoint: "/apd/", modul: "/apd", kosong: true,
  },
  {
    id: "laporan-kecelakaan", grup: GRUP[2], kode: "Bentuk 3 KK2 A", judul: "Laporan Kecelakaan",
    dasar: "Permenaker No. 03/MEN/1998 - wajib dilaporkan tertulis ke kantor Disnaker setempat paling lambat 2 x 24 jam",
    endpoint: "/incidents/", modul: "/insiden", kosong: true,
  },
  {
    id: "investigasi", grup: GRUP[2], kode: "K3-FRM-07", judul: "Laporan Investigasi Insiden",
    dasar: "PP No. 50 Tahun 2012 - pelaporan dan perbaikan kekurangan (elemen 8)",
    endpoint: "/incidents/", modul: "/insiden", kosong: true,
  },
  {
    id: "drill", grup: GRUP[2], kode: "K3-FRM-08", judul: "Laporan Simulasi Tanggap Darurat",
    dasar: "PP No. 50 Tahun 2012 (kesiapan tanggap darurat); Kepmenaker No. KEP.186/MEN/1999",
    endpoint: "/drill/", modul: "/drill", kosong: true,
  },
  {
    id: "mcu", grup: GRUP[3], kode: "K3-FRM-09", judul: "Rekapitulasi Pemeriksaan Kesehatan Tenaga Kerja",
    dasar: "Permenakertrans No. PER.02/MEN/1980 - pemeriksaan sebelum bekerja, berkala, dan khusus",
    ket: "Hanya memuat kesimpulan kelaikan kerja, tanpa diagnosis.", endpoint: "/mcu/", modul: "/kesehatan",
    rekap: true,
  },
  {
    id: "lingkungan-kerja", grup: GRUP[3], kode: "K3-FRM-10", judul: "Rekapitulasi Pengukuran Lingkungan Kerja",
    dasar: "Permenaker No. 5 Tahun 2018 tentang K3 Lingkungan Kerja", endpoint: "/lingkungan-kerja/",
    modul: "/kesehatan", rekap: true, lanskap: true,
  },
  {
    id: "limbah", grup: GRUP[3], kode: "K3-FRM-11", judul: "Logbook dan Neraca Limbah B3",
    dasar: "PP No. 22 Tahun 2021 - pengelolaan limbah B3 oleh penghasil", modul: "/limbah", periode: true,
    lanskap: true,
  },
  {
    id: "toolbox", grup: GRUP[4], kode: "K3-FRM-12", judul: "Daftar Hadir Toolbox Meeting",
    dasar: "PP No. 50 Tahun 2012 - komunikasi K3 & pengembangan kemampuan (elemen 12)",
    endpoint: "/toolbox/", modul: "/toolbox", kosong: true,
  },
  {
    id: "pelatihan", grup: GRUP[4], kode: "K3-FRM-13", judul: "Daftar Hadir dan Evaluasi Pelatihan / Safety Induction",
    dasar: "PP No. 50 Tahun 2012 - pengembangan keterampilan dan kemampuan (elemen 12)",
    endpoint: "/pelatihan/", modul: "/pelatihan", kosong: true,
  },
  {
    id: "notulen-p2k3", grup: GRUP[5], kode: "K3-FRM-14", judul: "Notulen Rapat P2K3",
    dasar: "Permenaker No. 13 Tahun 2025 tentang Panitia Pembina K3", endpoint: "/p2k3/", modul: "/p2k3", kosong: true,
  },
  {
    id: "laporan-p2k3", grup: GRUP[5], kode: "Lampiran Permenaker 13/2025", judul: "Laporan Pelaksanaan Kegiatan P2K3",
    dasar: "Permenaker No. 13 Tahun 2025 Pasal 11 - disampaikan ketua P2K3 ke Kepala Dinas Tenaga Kerja Provinsi setiap 6 bulan",
    ket: "Data terisi otomatis dari seluruh modul untuk semester yang dipilih.", modul: "/p2k3", semester: true,
  },
  {
    id: "daftar-induk", grup: GRUP[5], kode: "K3-FRM-15", judul: "Daftar Induk Dokumen SMK3",
    dasar: "PP No. 50 Tahun 2012 - pengendalian dokumen (elemen 4)", modul: "/dokumen-smk3", tunggal: true, lanskap: true,
    ket: "Pilih cakupan saat mencetak: dokumen berlaku, perlu ditinjau, atau semua; bisa per elemen.",
  },
  {
    id: "riwayat-dokumen", grup: GRUP[5], kode: "K3-FRM-16", judul: "Lembar Pengendalian & Riwayat Perubahan Dokumen",
    dasar: "PP No. 50 Tahun 2012 - pengendalian dokumen (elemen 4): perubahan dokumen ditinjau, disetujui, dan dicatat",
    endpoint: "/dokumen-smk3/", modul: "/dokumen-smk3", kosong: true, lanskap: true,
    ket: "Satu lembar per dokumen: identitas, distribusi, dan semua revisi / perpanjangan beserta ringkasannya.",
  },
];

export const byId = Object.fromEntries(DOKUMEN.map((d) => [d.id, d]));

export function semesterIni() {
  const d = new Date();
  return `${d.getFullYear()}-${d.getMonth() < 6 ? 1 : 2}`;
}
