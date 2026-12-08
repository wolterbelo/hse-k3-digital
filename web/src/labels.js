// Label & warna status yang dipakai di seluruh halaman. Ubah di sini agar konsisten.

export const KATEGORI = {
  UNSAFE_ACT: "Tindakan tidak aman",
  UNSAFE_CONDITION: "Kondisi tidak aman",
  NEAR_MISS: "Near miss",
  FIRST_AID: "First aid",
  MEDICAL: "Medical treatment",
  LTI: "LTI",
  FATALITY: "Fatal",
  PROPERTY_DAMAGE: "Kerusakan aset",
  ENVIRONMENT: "Lingkungan",
  FIRE: "Kebakaran",
};

export const KEPARAHAN = { RENDAH: "Rendah", SEDANG: "Sedang", TINGGI: "Tinggi", KRITIS: "Kritis" };

export const STATUS_INSIDEN = {
  DILAPORKAN: "Baru dilaporkan",
  DIVERIFIKASI: "Diverifikasi",
  INVESTIGASI: "Investigasi",
  SELESAI: "Selesai",
  DITOLAK: "Ditolak",
};

export const JENIS_PTW = {
  PANAS: "Pekerjaan panas",
  KETINGGIAN: "Ketinggian",
  RUANG_TERBATAS: "Ruang terbatas",
  LISTRIK: "Listrik / LOTO",
  PENGGALIAN: "Penggalian",
  ANGKAT_BERAT: "Angkat berat",
  BAHAN_KIMIA: "Bahan kimia",
  UMUM: "Umum",
};

export const STATUS_PTW = {
  DRAFT: "Draft",
  DIAJUKAN: "Menunggu pengawas",
  DISETUJUI_PENGAWAS: "Menunggu HSE",
  AKTIF: "Aktif",
  SELESAI: "Selesai",
  DITOLAK: "Ditolak",
  DIBATALKAN: "Dibatalkan",
};

export const TIPE_INSPEKSI = {
  APD: "Kepatuhan APD",
  APAR: "APAR & proteksi kebakaran",
  PERANCAH: "Perancah",
  ALAT_BERAT: "Alat berat",
  LISTRIK: "Instalasi listrik",
  HOUSEKEEPING: "Housekeeping / 5R",
  MESIN: "Mesin produksi",
  P3K: "Kotak P3K",
  UMUM: "Umum",
};

export const STATUS_CAPA = {
  TERBUKA: "Terbuka",
  PROSES: "Dalam proses",
  SELESAI: "Menunggu verifikasi",
  TERVERIFIKASI: "Closed",
};

export const JENIS_SOS = {
  KECELAKAAN: "Kecelakaan",
  KEBAKARAN: "Kebakaran",
  GAS: "Kebocoran gas",
  MEDIS: "Kondisi medis",
  EVAKUASI: "Evakuasi",
  LAINNYA: "Lainnya",
};

// tone -> warna badge (lihat .badge-* di styles.css)
export const TONE = {
  DILAPORKAN: "warn", DIVERIFIKASI: "info", INVESTIGASI: "info", SELESAI: "ok", DITOLAK: "mute",
  DIAJUKAN: "warn", DISETUJUI_PENGAWAS: "warn", AKTIF: "ok", DIBATALKAN: "mute", DRAFT: "mute",
  TERBUKA: "warn", PROSES: "info", TERVERIFIKASI: "ok",
  RENDAH: "mute", SEDANG: "info", TINGGI: "warn", KRITIS: "danger",
  DITANGANI: "warn", FALSE_ALARM: "mute",
  // modul tambahan
  DISETUJUI: "ok", EKSTREM: "danger",
  FIT: "ok", FIT_CATATAN: "info", UNFIT_SEMENTARA: "warn", UNFIT: "danger",
  TERJADWAL: "ok", SEGERA: "warn", TERLEWAT: "danger", JATUH_TEMPO: "danger", OK: "ok",
  AMAN: "ok", MELEWATI: "danger", KOSONG: "mute",
  BERLAKU: "ok", SEGERA_TINJAU: "warn", LEWAT_TINJAU: "danger", DICABUT: "mute", BELUM_ADA: "info",
  KADALUARSA: "danger", SEGERA_KADALUARSA: "warn", SEUMUR_HIDUP: "info",
  BAIK: "ok", CUKUP: "info", PERLU_PERBAIKAN: "warn",
  MASUK: "info", KELUAR: "ok",
};

// ---------- modul tambahan K3 ----------
export const TINGKAT_RISIKO = { RENDAH: "Rendah", SEDANG: "Sedang", TINGGI: "Tinggi", EKSTREM: "Ekstrem" };
export const TONE_RISIKO = { RENDAH: "ok", SEDANG: "info", TINGGI: "warn", EKSTREM: "danger" };
export const PELUANG = { 1: "1 - Hampir tidak mungkin", 2: "2 - Jarang", 3: "3 - Mungkin", 4: "4 - Sering", 5: "5 - Hampir pasti" };
export const KEPARAHAN_RISIKO = { 1: "1 - Tidak signifikan", 2: "2 - Ringan (P3K)", 3: "3 - Sedang (medis)", 4: "4 - Berat (hilang hari kerja)", 5: "5 - Fatal" };
export const HIERARKI = { Eliminasi: "Eliminasi", Substitusi: "Substitusi", "Rekayasa teknik": "Rekayasa teknik", Administrasi: "Administrasi", APD: "APD" };
export const KONDISI = { R: "Rutin", NR: "Non-rutin", D: "Darurat" };
export const BATAS_RISIKO = [[4, "RENDAH"], [9, "SEDANG"], [16, "TINGGI"], [25, "EKSTREM"]];
export function tingkatRisiko(p, k) {
  const s = Number(p) * Number(k);
  if (!s) return [null, null];
  for (const [maks, kode] of BATAS_RISIKO) if (s <= maks) return [s, kode];
  return [s, "EKSTREM"];
}

export const STATUS_DOK = { DRAFT: "Draft", DISETUJUI: "Disetujui" };
export const JENIS_PELATIHAN = {
  SAFETY_INDUCTION: "Safety induction", PELATIHAN_K3: "Pelatihan K3 internal",
  SERTIFIKASI: "Sertifikasi eksternal", SOSIALISASI: "Sosialisasi", LAINNYA: "Lainnya",
};
export const JENIS_MCU = { AWAL: "Sebelum bekerja", BERKALA: "Berkala", KHUSUS: "Khusus", LAINNYA: "Lainnya" };
export const KELAIKAN = { FIT: "Laik kerja", FIT_CATATAN: "Laik dengan catatan", UNFIT_SEMENTARA: "Tidak laik sementara", UNFIT: "Tidak laik" };
export const STATUS_JADWAL = { TERJADWAL: "Terjadwal", SEGERA: "≤ 30 hari", TERLEWAT: "Terlewat", "-": "-" };
export const FAKTOR_LK = {
  FISIKA: "Fisika", KIMIA: "Kimia", BIOLOGI: "Biologi", ERGONOMI: "Ergonomi",
  PSIKOLOGI: "Psikologi", PENCAHAYAAN: "Pencahayaan", HIGIENE: "Higiene & sanitasi",
};
export const ARAH_NAB = { MAKS: "Maksimum (tidak boleh melebihi)", MIN: "Minimum (tidak boleh kurang)" };
export const KATEGORI_APD = {
  KEPALA: "Pelindung kepala", MATA_MUKA: "Pelindung mata & muka", TELINGA: "Pelindung telinga",
  PERNAPASAN: "Pelindung pernapasan", TANGAN: "Pelindung tangan", KAKI: "Pelindung kaki",
  PAKAIAN: "Pakaian pelindung", JATUH: "Pelindung jatuh perorangan", PELAMPUNG: "Pelampung",
};
export const ALASAN_APD = { BARU: "Baru", RUSAK: "Pengganti rusak", HILANG: "Pengganti hilang", BERKALA: "Penggantian berkala" };
export const STATUS_GANTI = { OK: "Masih layak", SEGERA: "Ganti ≤ 30 hari", JATUH_TEMPO: "Waktunya ganti", "-": "-" };
export const JENIS_DRILL = {
  KEBAKARAN: "Kebakaran", EVAKUASI: "Evakuasi umum", GEMPA: "Gempa bumi",
  TUMPAHAN_B3: "Tumpahan B3", P3K: "P3K / korban", LAINNYA: "Lainnya",
};
export const HASIL_DRILL = { BAIK: "Baik", CUKUP: "Cukup", PERLU_PERBAIKAN: "Perlu perbaikan" };
export const ARAH_LIMBAH = { MASUK: "Masuk TPS", KELUAR: "Diserahkan" };
export const STATUS_LIMBAH = { AMAN: "Aman", SEGERA: "≤ 14 hari", MELEWATI: "Melewati batas", KOSONG: "Kosong" };
export const JENIS_DOK = {
  KEBIJAKAN: "Kebijakan", PROSEDUR: "Prosedur (SOP)", IK: "Instruksi kerja", FORMULIR: "Formulir",
  RENCANA: "Rencana / program K3", IZIN: "Izin / riksa uji", LAPORAN: "Laporan ke instansi",
  REKAMAN: "Rekaman / bukti", LAINNYA: "Lainnya",
};
export const ELEMEN_SMK3 = {
  1: "1. Pembangunan dan pemeliharaan komitmen",
  2: "2. Pembuatan dan pendokumentasian rencana K3",
  3: "3. Pengendalian perancangan dan peninjauan kontrak",
  4: "4. Pengendalian dokumen",
  5: "5. Pembelian dan pengendalian produk",
  6: "6. Keamanan bekerja berdasarkan SMK3",
  7: "7. Standar pemantauan",
  8: "8. Pelaporan dan perbaikan kekurangan",
  9: "9. Pengelolaan material dan perpindahannya",
  10: "10. Pengumpulan dan penggunaan data",
  11: "11. Pemeriksaan SMK3",
  12: "12. Pengembangan keterampilan dan kemampuan",
};
export const JENIS_RIWAYAT_DOK = {
  TERBIT: "Diterbitkan", REVISI: "Revisi", PERPANJANGAN: "Perpanjangan / pembaruan", FILE: "Penggantian file",
  CABUT: "Dicabut", AKTIF: "Diberlakukan kembali", UBAH: "Perubahan data",
};
export const CAKUPAN_DAFTAR_INDUK = {
  berlaku: "Dokumen berlaku (tanpa yang dicabut)",
  tinjau: "Perlu ditinjau (≤ 30 hari & lewat tinjau)",
  belum: "Belum ada file (dokumen yang masih harus disiapkan)",
  semua: "Semua dokumen (termasuk yang dicabut)",
};
export const STATUS_DOK_SMK3 = { BELUM_ADA: "Belum ada file", BERLAKU: "Berlaku", SEGERA_TINJAU: "Tinjau ≤ 30 hari", LEWAT_TINJAU: "Lewat tinjau", DICABUT: "Dicabut" };
export const STATUS_SERTIFIKAT = { AKTIF: "Aktif", SEGERA_KADALUARSA: "Habis ≤ 60 hari", KADALUARSA: "Kadaluarsa", SEUMUR_HIDUP: "Tanpa masa berlaku" };
export const UNSUR_P2K3 = { PENGUSAHA: "Pengusaha / manajemen", PEKERJA: "Pekerja" };
export const POSISI_P2K3 = { KETUA: "Ketua", SEKRETARIS: "Sekretaris", ANGGOTA: "Anggota" };

export const fmtDate = (s) =>
  s ? new Date(s).toLocaleDateString("id-ID", { day: "2-digit", month: "short", year: "numeric" }) : "-";
export const fmtDateTime = (s) =>
  s ? new Date(s).toLocaleString("id-ID", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" }) : "-";
export const fmtNum = (n, d = 0) =>
  n == null ? "–" : Number(n).toLocaleString("id-ID", { minimumFractionDigits: d, maximumFractionDigits: d });
