import 'dart:async';

import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../config.dart';
import '../services/api_service.dart';
import '../services/push_service.dart';
import '../widgets/common.dart';

/// Layar tim tanggap darurat (HSE Officer, Pengawas, Manajemen, Admin):
/// daftar SOS yang belum selesai, diperbarui otomatis tiap 10 detik.
/// Dibuka dari menu beranda atau langsung saat notifikasi SOS diketuk.
class SosAktifScreen extends StatefulWidget {
  const SosAktifScreen({super.key});

  /// Mencegah layar ini dibuka bertumpuk saat beberapa notifikasi SOS masuk.
  static bool terbuka = false;

  @override
  State<SosAktifScreen> createState() => _SosAktifScreenState();
}

class _SosAktifScreenState extends State<SosAktifScreen> {
  List<dynamic> _items = [];
  bool _loading = true;
  String? _error;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    SosAktifScreen.terbuka = true;
    _load();
    _timer = Timer.periodic(const Duration(seconds: 10), (_) => _load(diam: true));
  }

  @override
  void dispose() {
    SosAktifScreen.terbuka = false;
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _load({bool diam = false}) async {
    if (!diam) setState(() => _loading = true);
    try {
      final data = await ApiService.instance.get('/sos/aktif/');
      if (mounted) {
        setState(() {
          _items = data as List<dynamic>;
          _error = null;
        });
      }
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.status == 0 ? 'Tidak terhubung ke server. Mencoba lagi...' : e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _tangani(Map<String, dynamic> s) async {
    try {
      await ApiService.instance.post('/sos/${s['id']}/tangani/', {});
      await PushService.instance.hentikanAlarm(sosId: s['id'].toString());
      if (mounted) showMsg(context, 'Anda tercatat menangani SOS ini. Pelapor dan tim lain sudah dikabari.');
      _load(diam: true);
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.status == 0 ? 'Butuh sinyal untuk menangani SOS.' : e.message, error: true);
    }
  }

  Future<void> _selesai(Map<String, dynamic> s) async {
    final catatan = TextEditingController();
    bool palsu = false;
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setD) => AlertDialog(
          title: const Text('Tutup SOS'),
          content: Column(mainAxisSize: MainAxisSize.min, children: [
            TextField(
              controller: catatan,
              maxLines: 3,
              decoration: const InputDecoration(labelText: 'Catatan penanganan'),
            ),
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              value: palsu,
              onChanged: (v) => setD(() => palsu = v ?? false),
              title: const Text('Alarm palsu / tidak sengaja'),
            ),
          ]),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Batal')),
            TextButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Tutup SOS')),
          ],
        ),
      ),
    );
    if (ok != true) return;
    try {
      await ApiService.instance.post('/sos/${s['id']}/selesai/', {'catatan': catatan.text.trim(), 'false_alarm': palsu});
      await PushService.instance.hentikanAlarm(sosId: s['id'].toString());
      if (mounted) showMsg(context, 'SOS ditutup.');
      _load(diam: true);
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.status == 0 ? 'Butuh sinyal untuk menutup SOS.' : e.message, error: true);
    }
  }

  Future<void> _buka(Uri uri) async {
    final ok = await launchUrl(uri, mode: LaunchMode.externalApplication);
    if (!ok && mounted) showMsg(context, 'Tidak bisa membuka $uri', error: true);
  }

  @override
  Widget build(BuildContext context) {
    final bisaTangani = ApiService.instance.isHse;
    return Scaffold(
      appBar: AppBar(
        title: const Text('SOS aktif'),
        backgroundColor: const Color(Warna.merah),
        actions: [
          IconButton(
            tooltip: 'Matikan alarm',
            icon: const Icon(Icons.volume_off),
            onPressed: () async {
              await PushService.instance.hentikanAlarm();
              if (context.mounted) showMsg(context, 'Alarm dimatikan. SOS tetap aktif sampai ditangani.');
            },
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: _load,
        child: _loading
            ? ListView(children: const [Padding(padding: EdgeInsets.all(32), child: Center(child: CircularProgressIndicator()))])
            : ListView(
                padding: const EdgeInsets.only(bottom: 24),
                children: [
                  if (_error != null)
                    Container(
                      color: const Color(Warna.oranye).withValues(alpha: 0.12),
                      padding: const EdgeInsets.all(12),
                      child: Text(_error!, style: const TextStyle(color: Color(Warna.oranye), fontWeight: FontWeight.w600)),
                    ),
                  if (_items.isEmpty)
                    const Padding(
                      padding: EdgeInsets.all(32),
                      child: Text('Tidak ada SOS aktif.', textAlign: TextAlign.center, style: TextStyle(fontSize: 16)),
                    ),
                  for (final raw in _items) _kartu(raw as Map<String, dynamic>, bisaTangani),
                ],
              ),
      ),
    );
  }

  Widget _kartu(Map<String, dynamic> s, bool bisaTangani) {
    final aktif = s['status'] == 'AKTIF';
    final dari = s['pelapor_nama'] ?? s['device_nama'] ?? '-';
    final lat = s['latitude'], lng = s['longitude'];
    final hp = (s['pelapor_hp'] ?? '').toString();
    final siaran = (s['jumlah_siaran'] ?? 1) as int;
    return Card(
      margin: const EdgeInsets.fromLTRB(12, 12, 12, 0),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(8),
        side: BorderSide(color: aktif ? const Color(Warna.merah) : Colors.black12, width: aktif ? 2 : 1),
      ),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Icon(Icons.sos, color: aktif ? const Color(Warna.merah) : Colors.black54),
            const SizedBox(width: 8),
            Expanded(
              child: Text(s['jenis_display'] ?? 'SOS',
                  style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 17)),
            ),
            StatusChip(s['status'] ?? ''),
          ]),
          const SizedBox(height: 8),
          Text('Dari: $dari', style: const TextStyle(fontWeight: FontWeight.w600)),
          Text('Lokasi: ${s['lokasi'] ?? '-'}'),
          Text('Waktu: ${fmtTanggal(s['created_at'] as String?)}${siaran > 1 ? '   (disiarkan $siaran kali)' : ''}',
              style: const TextStyle(color: Colors.black54)),
          if ((s['pesan'] ?? '').toString().isNotEmpty) ...[
            const SizedBox(height: 6),
            Text(s['pesan'].toString()),
          ],
          if (s['ditangani_oleh_nama'] != null) ...[
            const SizedBox(height: 6),
            Text('Ditangani oleh ${s['ditangani_oleh_nama']}',
                style: const TextStyle(color: Color(Warna.biru), fontWeight: FontWeight.w600)),
          ],
          const SizedBox(height: 10),
          Wrap(spacing: 8, runSpacing: 8, children: [
            if (lat != null && lng != null)
              OutlinedButton.icon(
                onPressed: () => _buka(Uri.parse('https://maps.google.com/?q=$lat,$lng')),
                icon: const Icon(Icons.map_outlined),
                label: const Text('Peta'),
              ),
            if (hp.isNotEmpty)
              OutlinedButton.icon(
                onPressed: () => _buka(Uri(scheme: 'tel', path: hp)),
                icon: const Icon(Icons.call),
                label: const Text('Telepon pelapor'),
              ),
            if (bisaTangani && aktif)
              FilledButton.icon(
                style: FilledButton.styleFrom(backgroundColor: const Color(Warna.merah), minimumSize: const Size(0, 44)),
                onPressed: () => _tangani(s),
                icon: const Icon(Icons.directions_run),
                label: const Text('Saya tangani'),
              ),
            if (bisaTangani && !aktif)
              FilledButton.icon(
                style: FilledButton.styleFrom(minimumSize: const Size(0, 44)),
                onPressed: () => _selesai(s),
                icon: const Icon(Icons.check),
                label: const Text('Selesai'),
              ),
          ]),
        ]),
      ),
    );
  }
}
