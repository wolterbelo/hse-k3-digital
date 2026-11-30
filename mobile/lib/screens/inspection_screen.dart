import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:uuid/uuid.dart';

import '../config.dart';
import '../services/local_db.dart';
import '../services/location_service.dart';
import '../services/sync_service.dart';
import '../widgets/common.dart';

/// Inspeksi berbasis template checklist (template diunduh saat sinkron -> bisa offline).
class InspectionScreen extends StatefulWidget {
  const InspectionScreen({super.key});
  @override
  State<InspectionScreen> createState() => _InspectionScreenState();
}

class _InspectionScreenState extends State<InspectionScreen> {
  List<Map<String, dynamic>> _templates = [];
  Map<String, dynamic>? _tpl;
  List<Map<String, dynamic>> _items = [];
  final _lokasi = TextEditingController();
  final _catatan = TextEditingController();
  final List<String> _foto = [];

  @override
  void initState() {
    super.initState();
    LocalDb.instance.cache('checklist_templates').then((t) => setState(() => _templates = t));
  }

  void _pilih(Map<String, dynamic>? t) {
    setState(() {
      _tpl = t;
      _items = t == null
          ? []
          : (t['items'] as List).map((i) => <String, dynamic>{'item': i['item'], 'hasil': '', 'catatan': ''}).toList();
    });
  }

  double get _skor {
    final s = _items.where((i) => i['hasil'] == 'SESUAI').length;
    final t = _items.where((i) => i['hasil'] == 'TIDAK_SESUAI').length;
    return s + t == 0 ? 0 : s * 100 / (s + t);
  }

  Future<void> _simpan() async {
    if (_tpl == null || _lokasi.text.trim().isEmpty) {
      showMsg(context, 'Pilih template dan isi lokasi', error: true);
      return;
    }
    final kosong = _items.where((i) => i['hasil'] == '').length;
    if (kosong > 0) {
      showMsg(context, 'Masih ada $kosong item yang belum dinilai', error: true);
      return;
    }
    final pos = await LocationService.current(timeout: const Duration(seconds: 5));
    await SyncService.instance.enqueue('inspections', {
      'id': const Uuid().v4(),
      'template': _tpl!['id'],
      'tipe': _tpl!['tipe'],
      'lokasi': _lokasi.text.trim(),
      'tanggal': DateTime.now().toUtc().toIso8601String(),
      'checklist_json': _items,
      'catatan': _catatan.text.trim(),
      if (pos != null) 'latitude': LocationService.fmt(pos.latitude),
      if (pos != null) 'longitude': LocationService.fmt(pos.longitude),
    }, foto: _foto);
    if (!mounted) return;
    showMsg(context, 'Inspeksi disimpan. Temuan otomatis menjadi CAPA.');
    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Inspeksi')),
      body: _templates.isEmpty
          ? const Padding(
              padding: EdgeInsets.all(24),
              child: Text('Template checklist belum diunduh. Sambungkan ke internet lalu tarik layar beranda ke bawah untuk sinkron.'),
            )
          : ListView(padding: const EdgeInsets.all(16), children: [
              DropdownButtonFormField<Map<String, dynamic>>(
                initialValue: _tpl,
                decoration: const InputDecoration(labelText: 'Template checklist'),
                items: _templates.map((t) => DropdownMenuItem(value: t, child: Text(t['nama']))).toList(),
                onChanged: _pilih,
              ),
              const SizedBox(height: 12),
              TextField(controller: _lokasi, decoration: const InputDecoration(labelText: 'Lokasi')),
              const SizedBox(height: 8),
              for (var i = 0; i < _items.length; i++) _row(i),
              if (_items.isNotEmpty) ...[
                const SizedBox(height: 12),
                Text('Skor sementara: ${_skor.toStringAsFixed(1)}%',
                    style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
                const SizedBox(height: 12),
                TextField(controller: _catatan, maxLines: 3, decoration: const InputDecoration(labelText: 'Catatan umum')),
                const SizedBox(height: 8),
                OutlinedButton.icon(
                  onPressed: () async {
                    final x = await ImagePicker().pickImage(source: ImageSource.camera, imageQuality: 70, maxWidth: 1600);
                    if (x != null) setState(() => _foto.add(x.path));
                  },
                  icon: const Icon(Icons.photo_camera),
                  label: Text('Foto temuan (${_foto.length})'),
                ),
                const SizedBox(height: 20),
                FilledButton(onPressed: _simpan, child: const Text('Simpan inspeksi')),
              ],
            ]),
    );
  }

  Widget _row(int i) {
    final it = _items[i];
    Widget opt(String v, String label, Color c) => Expanded(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 2),
            child: ChoiceChip(
              label: SizedBox(width: double.infinity, child: Text(label, textAlign: TextAlign.center)),
              selected: it['hasil'] == v,
              selectedColor: c.withValues(alpha: 0.2),
              onSelected: (_) => setState(() => it['hasil'] = v),
            ),
          ),
        );
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 10),
      decoration: const BoxDecoration(border: Border(bottom: BorderSide(color: Color(0xFFD5D9D4)))),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(it['item'], style: const TextStyle(fontWeight: FontWeight.w600)),
        const SizedBox(height: 6),
        Row(children: [
          opt('SESUAI', 'Sesuai', const Color(Warna.hijau)),
          opt('TIDAK_SESUAI', 'Tidak sesuai', const Color(Warna.merah)),
          opt('NA', 'N/A', Colors.grey),
        ]),
        if (it['hasil'] == 'TIDAK_SESUAI')
          Padding(
            padding: const EdgeInsets.only(top: 6),
            child: TextField(
              decoration: const InputDecoration(hintText: 'Temuan apa? (menjadi uraian CAPA)', isDense: true),
              onChanged: (v) => it['catatan'] = v,
            ),
          ),
      ]),
    );
  }
}
