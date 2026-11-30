# Aplikasi Mobile HSE K3 (Flutter)

Aplikasi untuk pekerja lapangan, pengawas, dan HSE officer. Semua formulir **tetap bisa diisi tanpa sinyal**;
data disimpan di HP (SQLite) lalu dikirim otomatis saat sinyal kembali.

## 1. Persiapan (sekali saja)

1. Install Flutter SDK versi **3.35 atau lebih baru**: https://docs.flutter.dev/get-started/install
2. Install Android Studio (untuk emulator & Android SDK), lalu jalankan `flutter doctor` sampai hijau.

## 2. Membuat folder platform (android/ios)

Folder ini hanya berisi kode Dart (`lib/`) dan `pubspec.yaml`. Buat folder platform dengan:

```bash
cd mobile
flutter create --org com.perusahaan --project-name hse_k3_mobile --platforms android,ios .
flutter pub get
```

`flutter create .` tidak menimpa `lib/` dan `pubspec.yaml` yang sudah ada.
Hapus `test/widget_test.dart` bawaan bila gagal dijalankan (merujuk `MyApp` yang tidak ada).

## 3. Izin Android

Buka `android/app/src/main/AndroidManifest.xml`, tambahkan di atas tag `<application>`:

```xml
<uses-permission android:name="android.permission.INTERNET"/>
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>
<uses-permission android:name="android.permission.CAMERA"/>
<queries>
  <intent><action android:name="android.intent.action.DIAL"/></intent>
</queries>
```

Lalu pada tag `<application ...>` tambahkan atribut berikut **khusus development** (agar boleh memanggil
server `http://` tanpa SSL):

```xml
android:usesCleartextTraffic="true"
```

Untuk iOS tambahkan `NSLocationWhenInUseUsageDescription`, `NSCameraUsageDescription`,
`NSPhotoLibraryUsageDescription` di `ios/Runner/Info.plist`.

## 4. Menjalankan

1. Jalankan backend: `python manage.py runserver 0.0.0.0:8000` (lihat README utama).
2. `flutter run`
3. Di layar login, tombol **Pengaturan server**:
   - Emulator Android: `http://10.0.2.2:8000` (default)
   - HP asli (satu WiFi dengan laptop): `http://IP-LAPTOP:8000`, mis. `http://192.168.1.10:8000`.
     Tambahkan IP tersebut ke `ALLOWED_HOSTS` di `backend/.env`.
4. Login dengan akun demo `pekerja1` / `hse12345` (atau `hse`, `pengawas`).

## 5. Cara menguji mode offline

1. Login saat online (agar template checklist & data terunduh).
2. Aktifkan **mode pesawat**.
3. Buat laporan bahaya + foto. Bar atas berubah oranye: "data tersimpan di HP".
4. Matikan mode pesawat. Dalam beberapa detik laporan terkirim, mendapat nomor `INS-2026-xxxx`,
   dan muncul di web dashboard.

## Struktur kode

```
lib/
├── main.dart                    # titik masuk, tema, login gate
├── config.dart                  # alamat server, nomor darurat, label & warna
├── services/
│   ├── api_service.dart         # REST API + token JWT
│   ├── local_db.dart            # SQLite: outbox, cache, kv
│   ├── sync_service.dart        # offline-first sync (push, upload foto, pull)
│   └── location_service.dart    # GPS
├── widgets/common.dart          # StatusChip, SyncBar, helper
└── screens/
    ├── login_screen.dart
    ├── home_screen.dart         # menu + tombol DARURAT
    ├── report_hazard_screen.dart
    ├── my_reports_screen.dart
    ├── ptw_screen.dart          # daftar + form PTW, approve dari HP
    ├── inspection_screen.dart   # checklist (khusus pengawas/HSE)
    ├── capa_screen.dart
    └── sos_screen.dart          # tahan 2 detik untuk kirim SOS
```

## Catatan

- Kode ini ditulis untuk Flutter 3.35+. Bila memakai Flutter lebih lama dan muncul error
  `initialValue` pada `DropdownButtonFormField`, ganti `initialValue:` menjadi `value:`.
- Push notification (FCM) belum dipasang di sisi aplikasi. Langkahnya ada di `docs/ROADMAP.md`.
