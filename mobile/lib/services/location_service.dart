import 'package:geolocator/geolocator.dart';

/// Ambil koordinat GPS. Mengembalikan null bila izin ditolak / GPS mati,
/// sehingga laporan tetap bisa dikirim tanpa koordinat.
class LocationService {
  static Future<Position?> current({Duration timeout = const Duration(seconds: 10)}) async {
    try {
      if (!await Geolocator.isLocationServiceEnabled()) return null;
      var perm = await Geolocator.checkPermission();
      if (perm == LocationPermission.denied) perm = await Geolocator.requestPermission();
      if (perm == LocationPermission.denied || perm == LocationPermission.deniedForever) return null;
      return await Geolocator.getCurrentPosition(
        locationSettings: LocationSettings(accuracy: LocationAccuracy.high, timeLimit: timeout),
      );
    } catch (_) {
      return await Geolocator.getLastKnownPosition();
    }
  }

  static String fmt(double v) => v.toStringAsFixed(7);
}
