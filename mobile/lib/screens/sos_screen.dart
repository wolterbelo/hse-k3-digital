import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:uuid/uuid.dart';

import '../config.dart';
import '../services/api_service.dart';
import '../services/location_service.dart';
import '../services/sync_service.dart';

/// Tombol darurat. Tahan 2 detik untuk mengirim (mencegah terpencet tidak sengaja).
/// Bila tidak ada sinyal, SOS disimpan di antrian DAN pengguna diarahkan menelepon.
class SosScreen extends StatefulWidget {
  const SosScreen({super.key});
  @override
  State<SosScreen> createState() => _SosScreenState();
}

class _SosScreenState extends State<SosScreen> {
  String _jenis = 'KECELAKAAN';
  final _pesan = TextEditingController();
  double _progress = 0;
  Timer? _hold;
  String? _hasil; // null = belum dikirim
  bool _terkirim = false;

  void _mulaiTahan() {
    _hold?.cancel();
    _hold = Timer.periodic(const Duration(milliseconds: 50), (t) {
      setState(() => _progress += 0.025);
      if (_progress >= 1) {
        t.cancel();
        _kirim();
      }
    });
  }

  void _lepas() {
    if (_progress < 1) {
      _hold?.cancel();
      setState(() => _progress = 0);
    }
  }

  Future<void> _kirim() async {
    HapticFeedback.heavyImpact();
    setState(() => _hasil = 'Mengirim sinyal darurat...');
    final pos = await LocationService.current(timeout: const Duration(seconds: 5));
    final payload = <String, dynamic>{
      'id': const Uuid().v4(),
      'jenis': _jenis,
      'pesan': _pesan.text.trim(),
      if (pos != null) 'latitude': LocationService.fmt(pos.latitude),
      if (pos != null) 'longitude': LocationService.fmt(pos.longitude),
    };
    try {
      await ApiService.instance.post('/sos/', payload);
      setState(() {
        _terkirim = true;
        _hasil = 'SOS terkirim. Tim HSE & pengawas sudah menerima notifikasi beserta lokasi Anda. Tetap di tempat aman.';
      });
    } on ApiException {
      await SyncService.instance.enqueue('sos', payload);
      setState(() {
        _terkirim = false;
        _hasil = 'Tidak ada sinyal. SOS disimpan dan akan dikirim otomatis. SEGERA TELEPON atau gunakan radio.';
      });
    }
  }

  Future<void> _telepon() => launchUrl(Uri(scheme: 'tel', path: AppConfig.nomorDarurat));

  @override
  void dispose() {
    _hold?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    const merah = Color(Warna.merah);
    return Scaffold(
      appBar: AppBar(title: const Text('Darurat'), backgroundColor: merah),
      body: ListView(padding: const EdgeInsets.all(20), children: [
        if (_hasil == null) ...[
          const Text('Jenis kejadian', style: TextStyle(fontWeight: FontWeight.w600)),
          const SizedBox(height: 8),
          Wrap(spacing: 8, runSpacing: 8, children: [
            for (final e in jenisSos.entries)
              ChoiceChip(
                label: Text(e.value),
                selected: _jenis == e.key,
                onSelected: (_) => setState(() => _jenis = e.key),
              ),
          ]),
          const SizedBox(height: 12),
          TextField(controller: _pesan, decoration: const InputDecoration(labelText: 'Keterangan singkat (opsional)')),
          const SizedBox(height: 28),
          Center(
            child: GestureDetector(
              onTapDown: (_) => _mulaiTahan(),
              onTapUp: (_) => _lepas(),
              onTapCancel: _lepas,
              child: Stack(alignment: Alignment.center, children: [
                SizedBox(
                  width: 220,
                  height: 220,
                  child: CircularProgressIndicator(value: _progress, strokeWidth: 10, color: Colors.black87, backgroundColor: const Color(0x22C62828)),
                ),
                Container(
                  width: 190,
                  height: 190,
                  decoration: const BoxDecoration(color: merah, shape: BoxShape.circle),
                  alignment: Alignment.center,
                  child: const Text('SOS', style: TextStyle(color: Colors.white, fontSize: 56, fontWeight: FontWeight.w900)),
                ),
              ]),
            ),
          ),
          const SizedBox(height: 16),
          const Text('Tekan dan tahan 2 detik untuk mengirim', textAlign: TextAlign.center),
        ] else ...[
          Icon(_terkirim ? Icons.check_circle : Icons.warning_amber_rounded, size: 72, color: _terkirim ? const Color(Warna.hijau) : merah),
          const SizedBox(height: 16),
          Text(_hasil!, textAlign: TextAlign.center, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
        ],
        const SizedBox(height: 32),
        OutlinedButton.icon(
          onPressed: _telepon,
          icon: const Icon(Icons.call),
          label: Text('${AppConfig.namaNomorDarurat} (${AppConfig.nomorDarurat})'),
          style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(52), foregroundColor: merah),
        ),
      ]),
    );
  }
}
