/// Konfigurasi aplikasi. Ubah sesuai kebutuhan perusahaan.
class AppConfig {
  /// Alamat backend default.
  /// - Emulator Android  : http://10.0.2.2:8000  (10.0.2.2 = localhost komputer)
  /// - HP asli satu WiFi : http://192.168.x.x:8000 (IP laptop yang menjalankan Django)
  /// - Production        : https://hse.perusahaan.co.id
  /// Alamat ini juga bisa diubah dari layar login (tombol "Pengaturan server").
  /// Saat membuat APK bisa langsung diisi: flutter build apk --dart-define=SERVER_URL=http://192.168.1.10:8000
  /// (buat-apk.bat menanyakannya otomatis).
  static const String defaultBaseUrl =
      String.fromEnvironment('SERVER_URL', defaultValue: 'http://10.0.2.2:8000');

  /// Nomor telepon darurat internal (pos security / klinik). Muncul di layar SOS.
  static const String nomorDarurat = '112';
  static const String namaNomorDarurat = 'Panggilan darurat';

  /// Interval sinkron otomatis saat aplikasi terbuka.
  static const Duration intervalSinkron = Duration(minutes: 1);
}

/// Warna rambu K3 - samakan dengan web dashboard.
class Warna {
  static const ink = 0xFF1D2A2E;
  static const beton = 0xFFEEF0EC;
  static const kuning = 0xFFF2B705;
  static const hijau = 0xFF1F7A4D;
  static const merah = 0xFFC62828;
  static const oranye = 0xFFA85A00;
  static const biru = 0xFF1F5F8B;
}

const Map<String, String> kategoriInsiden = {
  'UNSAFE_CONDITION': 'Kondisi tidak aman',
  'UNSAFE_ACT': 'Tindakan tidak aman',
  'NEAR_MISS': 'Nyaris celaka (near miss)',
  'FIRST_AID': 'Pertolongan pertama',
  'MEDICAL': 'Perawatan medis',
  'LTI': 'Kecelakaan hilang hari kerja',
  'PROPERTY_DAMAGE': 'Kerusakan aset',
  'ENVIRONMENT': 'Pencemaran lingkungan',
  'FIRE': 'Kebakaran',
};

const Map<String, String> keparahan = {
  'RENDAH': 'Rendah',
  'SEDANG': 'Sedang',
  'TINGGI': 'Tinggi',
  'KRITIS': 'Kritis',
};

const Map<String, String> jenisPtw = {
  'PANAS': 'Pekerjaan panas (las/gerinda)',
  'KETINGGIAN': 'Bekerja di ketinggian',
  'RUANG_TERBATAS': 'Ruang terbatas',
  'LISTRIK': 'Listrik / LOTO',
  'PENGGALIAN': 'Penggalian',
  'ANGKAT_BERAT': 'Angkat berat',
  'BAHAN_KIMIA': 'Bahan kimia',
  'UMUM': 'Umum',
};

const Map<String, String> jenisSos = {
  'KECELAKAAN': 'Kecelakaan / ada korban',
  'KEBAKARAN': 'Kebakaran',
  'GAS': 'Kebocoran gas / kimia',
  'MEDIS': 'Kondisi medis',
  'EVAKUASI': 'Perlu evakuasi',
  'LAINNYA': 'Lainnya',
};

const Map<String, String> statusLabel = {
  'DILAPORKAN': 'Baru dilaporkan',
  'DIVERIFIKASI': 'Diverifikasi',
  'INVESTIGASI': 'Investigasi',
  'SELESAI': 'Selesai',
  'DITOLAK': 'Ditolak',
  'DIAJUKAN': 'Menunggu pengawas',
  'DISETUJUI_PENGAWAS': 'Menunggu HSE',
  'AKTIF': 'Aktif',
  'DIBATALKAN': 'Dibatalkan',
  'TERBUKA': 'Terbuka',
  'PROSES': 'Dalam proses',
  'TERVERIFIKASI': 'Closed',
  'PENDING': 'Menunggu sinyal',
  'ERROR': 'Gagal terkirim',
  'DITANGANI': 'Sedang ditangani',
  'FALSE_ALARM': 'Alarm palsu',
  'DRAFT': 'Draft',
  'DISETUJUI': 'Disetujui',
};
