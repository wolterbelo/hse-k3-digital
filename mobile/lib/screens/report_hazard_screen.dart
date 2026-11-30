import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:uuid/uuid.dart';
import 'dart:io';

import '../config.dart';
import '../services/location_service.dart';
import '../services/sync_service.dart';
import '../widgets/common.dart';

/// Form lapor bahaya - bekerja penuh tanpa sinyal.
/// Data & foto disimpan di HP lalu dikirim otomatis oleh SyncService.
class ReportHazardScreen extends StatefulWidget {
  const ReportHazardScreen({super.key});
  @override
  State<ReportHazardScreen> createState() => _ReportHazardScreenState();
}

class _ReportHazardScreenState extends State<ReportHazardScreen> {
  final _form = GlobalKey<FormState>();
  final _judul = TextEditingController();
  final _desk = TextEditingController();
  final _lokasi = TextEditingController();
  final _korban = TextEditingController();
  String _kategori = 'UNSAFE_CONDITION';
  String _keparahan = 'RENDAH';
  double? _lat, _lng;
  bool _gpsLoading = false;
  final List<String> _foto = [];

  @override
  void initState() {
    super.initState();
    _ambilGps();
  }

  Future<void> _ambilGps() async {
    setState(() => _gpsLoading = true);
    final p = await LocationService.current();
    if (!mounted) return;
    setState(() {
      _gpsLoading = false;
      _lat = p?.latitude;
      _lng = p?.longitude;
    });
  }

  Future<void> _ambilFoto(ImageSource src) async {
    final x = await ImagePicker().pickImage(source: src, imageQuality: 70, maxWidth: 1600);
    if (x != null) setState(() => _foto.add(x.path));
  }

  bool get _adaKorban => ['FIRST_AID', 'MEDICAL', 'LTI'].contains(_kategori);

  Future<void> _kirim() async {
    if (!_form.currentState!.validate()) return;
    final payload = <String, dynamic>{
      'id': const Uuid().v4(), // ID dibuat di HP -> aman walau offline
      'kategori': _kategori,
      'tingkat_keparahan': _keparahan,
      'judul': _judul.text.trim(),
      'deskripsi': _desk.text.trim(),
      'lokasi': _lokasi.text.trim(),
      'waktu_kejadian': DateTime.now().toUtc().toIso8601String(),
      if (_lat != null) 'latitude': LocationService.fmt(_lat!),
      if (_lng != null) 'longitude': LocationService.fmt(_lng!),
      if (_adaKorban) 'nama_korban': _korban.text.trim(),
    };
    await SyncService.instance.enqueue('incidents', payload, foto: _foto);
    if (!mounted) return;
    showMsg(context,
        SyncService.instance.online ? 'Laporan dikirim. Terima kasih sudah peduli K3!' : 'Tersimpan di HP, terkirim otomatis saat ada sinyal.');
    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Lapor bahaya')),
      body: Form(
        key: _form,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            DropdownButtonFormField<String>(
              initialValue: _kategori,
              decoration: const InputDecoration(labelText: 'Jenis laporan'),
              items: kategoriInsiden.entries.map((e) => DropdownMenuItem(value: e.key, child: Text(e.value))).toList(),
              onChanged: (v) => setState(() => _kategori = v!),
            ),
            const SizedBox(height: 12),
            const Text('Tingkat keparahan', style: TextStyle(fontWeight: FontWeight.w600)),
            const SizedBox(height: 6),
            SegmentedButton<String>(
              segments: keparahan.entries.map((e) => ButtonSegment(value: e.key, label: Text(e.value))).toList(),
              selected: {_keparahan},
              onSelectionChanged: (s) => setState(() => _keparahan = s.first),
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _judul,
              decoration: const InputDecoration(labelText: 'Judul singkat', hintText: 'Kabel panel terkelupas'),
              validator: (v) => (v == null || v.trim().isEmpty) ? 'Wajib diisi' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _desk,
              maxLines: 4,
              decoration: const InputDecoration(labelText: 'Apa yang terjadi / dilihat'),
              validator: (v) => (v == null || v.trim().isEmpty) ? 'Wajib diisi' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(controller: _lokasi, decoration: const InputDecoration(labelText: 'Lokasi / area')),
            if (_adaKorban) ...[
              const SizedBox(height: 12),
              TextFormField(controller: _korban, decoration: const InputDecoration(labelText: 'Nama korban')),
            ],
            const SizedBox(height: 12),
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: Icon(Icons.my_location, color: _lat != null ? const Color(Warna.hijau) : Colors.black45),
              title: Text(_gpsLoading
                  ? 'Membaca GPS...'
                  : _lat != null
                      ? 'GPS: ${_lat!.toStringAsFixed(5)}, ${_lng!.toStringAsFixed(5)}'
                      : 'Lokasi GPS tidak tersedia'),
              trailing: TextButton(onPressed: _ambilGps, child: const Text('Ulangi')),
            ),
            const Text('Foto', style: TextStyle(fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            Wrap(spacing: 8, runSpacing: 8, children: [
              for (final f in _foto)
                Stack(children: [
                  ClipRRect(
                    borderRadius: BorderRadius.circular(4),
                    child: Image.file(File(f), width: 96, height: 96, fit: BoxFit.cover),
                  ),
                  Positioned(
                    right: 0,
                    child: InkWell(
                      onTap: () => setState(() => _foto.remove(f)),
                      child: const CircleAvatar(radius: 12, backgroundColor: Colors.black54, child: Icon(Icons.close, size: 14, color: Colors.white)),
                    ),
                  ),
                ]),
              OutlinedButton.icon(
                onPressed: () => _ambilFoto(ImageSource.camera),
                icon: const Icon(Icons.photo_camera),
                label: const Text('Kamera'),
              ),
              OutlinedButton.icon(
                onPressed: () => _ambilFoto(ImageSource.gallery),
                icon: const Icon(Icons.photo_library_outlined),
                label: const Text('Galeri'),
              ),
            ]),
            const SizedBox(height: 24),
            FilledButton(onPressed: _kirim, child: const Text('Kirim laporan')),
          ],
        ),
      ),
    );
  }
}
