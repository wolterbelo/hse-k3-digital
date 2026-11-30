import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:uuid/uuid.dart';

import '../config.dart';
import '../services/api_service.dart';
import '../services/local_db.dart';
import '../services/location_service.dart';
import '../services/sync_service.dart';
import '../widgets/bukti_sheet.dart';
import '../widgets/common.dart';

/// Daftar PTW milik saya (atau semua untuk pengawas/HSE) + tombol ajukan.
class PtwScreen extends StatefulWidget {
  const PtwScreen({super.key});
  @override
  State<PtwScreen> createState() => _PtwScreenState();
}

class _PtwScreenState extends State<PtwScreen> {
  List<Map<String, dynamic>> _items = [];

  @override
  void initState() {
    super.initState();
    SyncService.instance.addListener(_load);
    _load();
  }

  @override
  void dispose() {
    SyncService.instance.removeListener(_load);
    super.dispose();
  }

  Future<void> _load() async {
    final db = LocalDb.instance;
    final server = await db.cache('ptw');
    final ids = server.map((e) => e['id']).toSet();
    final lokal = (await db.outbox(koleksi: 'ptw')).where((r) => !ids.contains(r['id'])).map((r) {
      return {...jsonDecode(r['payload'] as String) as Map<String, dynamic>, 'nomor': 'Belum bernomor', 'status': r['status'] == 'ERROR' ? 'ERROR' : 'PENDING'};
    }).toList();
    if (mounted) setState(() => _items = [...lokal, ...server]);
  }

  /// Pengawas / HSE bisa menyetujui langsung dari HP (butuh sinyal).
  Future<void> _putuskan(Map<String, dynamic> p, String aksi) async {
    try {
      await ApiService.instance.post('/ptw/${p['id']}/$aksi/', {'catatan': ''});
      await SyncService.instance.syncNow();
      if (mounted) showMsg(context, aksi == 'setujui' ? 'PTW disetujui' : 'PTW ditolak');
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.message, error: true);
    }
  }

  /// Menutup PTW (pekerjaan selesai) WAJIB foto / scan PTW yang sudah ditandatangani.
  Future<void> _tutup(Map<String, dynamic> p) async {
    final bukti = await mintaBukti(
      context,
      judul: 'Tutup ${p['nomor'] ?? 'PTW'}',
      penjelasan: 'Foto / scan lembar PTW (dan LOTO bila ada) yang sudah ditandatangani penutupannya: area aman, peralatan kembali normal.',
      labelCatatan: 'Catatan penutupan',
      tombol: 'Unggah & tutup izin',
    );
    if (bukti == null) return;
    try {
      await ApiService.instance.postBukti('/ptw/${p['id']}/tutup/', bukti.path, fields: {'catatan': bukti.catatan});
      await SyncService.instance.syncNow();
      if (mounted) showMsg(context, 'PTW ditutup, scan tersimpan sebagai bukti');
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.status == 0 ? 'Butuh sinyal untuk menutup PTW.' : e.message, error: true);
    }
  }

  bool _bisaTutup(Map<String, dynamic> p) {
    final api = ApiService.instance;
    return p['status'] == 'AKTIF' && (api.isHse || p['pemohon'] == api.user?['id']);
  }

  bool _bisaApprove(String status) {
    final role = ApiService.instance.role;
    return (status == 'DIAJUKAN' && ['PENGAWAS', 'ADMIN'].contains(role)) ||
        (status == 'DISETUJUI_PENGAWAS' && ['HSE_OFFICER', 'ADMIN'].contains(role));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Izin kerja (PTW)')),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () async {
          await Navigator.push(context, MaterialPageRoute(builder: (_) => const PtwFormScreen()));
          _load();
        },
        icon: const Icon(Icons.add),
        label: const Text('Ajukan PTW'),
      ),
      body: Column(children: [
        const SyncBar(),
        Expanded(
          child: RefreshIndicator(
            onRefresh: SyncService.instance.syncNow,
            child: ListView.builder(
              padding: const EdgeInsets.only(bottom: 90),
              itemCount: _items.length,
              itemBuilder: (_, i) {
                final p = _items[i];
                final status = p['status'] as String? ?? '';
                return Card(
                  margin: const EdgeInsets.fromLTRB(12, 10, 12, 0),
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Row(children: [
                        Expanded(child: Text(p['judul'] ?? '-', style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16))),
                        StatusChip(status),
                      ]),
                      const SizedBox(height: 4),
                      Text('${p['nomor']}  ${jenisPtw[p['jenis_pekerjaan']] ?? ''}'),
                      Text('${p['lokasi'] ?? ''}  ${fmtTanggal(p['mulai'])} s.d. ${fmtTanggal(p['selesai'])}',
                          style: const TextStyle(color: Colors.black54)),
                      if (_bisaApprove(status))
                        Padding(
                          padding: const EdgeInsets.only(top: 10),
                          child: Row(children: [
                            Expanded(
                              child: FilledButton(
                                style: FilledButton.styleFrom(backgroundColor: const Color(Warna.hijau), minimumSize: const Size(0, 42)),
                                onPressed: () => _putuskan(p, 'setujui'),
                                child: const Text('Setujui'),
                              ),
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: OutlinedButton(onPressed: () => _putuskan(p, 'tolak'), child: const Text('Tolak')),
                            ),
                          ]),
                        ),
                      if (_bisaTutup(p))
                        Padding(
                          padding: const EdgeInsets.only(top: 10),
                          child: OutlinedButton.icon(
                            style: OutlinedButton.styleFrom(minimumSize: const Size(double.infinity, 42)),
                            onPressed: () => _tutup(p),
                            icon: const Icon(Icons.task_alt),
                            label: const Text('Tutup izin (unggah scan)'),
                          ),
                        ),
                      if (status == 'SELESAI')
                        Padding(
                          padding: const EdgeInsets.only(top: 6),
                          child: Text(
                            (p['bukti_penutupan'] ?? '').toString().isNotEmpty
                                ? 'Ditutup, scan bertanda tangan tersimpan.'
                                : 'Ditutup tanpa scan (data lama).',
                            style: const TextStyle(color: Colors.black54),
                          ),
                        ),
                    ]),
                  ),
                );
              },
            ),
          ),
        ),
      ]),
    );
  }
}

class PtwFormScreen extends StatefulWidget {
  const PtwFormScreen({super.key});
  @override
  State<PtwFormScreen> createState() => _PtwFormScreenState();
}

class _PtwFormScreenState extends State<PtwFormScreen> {
  final _form = GlobalKey<FormState>();
  final _judul = TextEditingController();
  final _lokasi = TextEditingController();
  final _desk = TextEditingController();
  final _kontraktor = TextEditingController();
  final _jumlah = TextEditingController(text: '2');
  String _jenis = 'PANAS';
  DateTime _mulai = DateTime.now();
  DateTime _selesai = DateTime.now().add(const Duration(hours: 8));

  // APD & pengendalian umum - centang yang berlaku. Silakan tambah sesuai perusahaan.
  static const _opsiApd = ['Helm', 'Sepatu safety', 'Kacamata', 'Sarung tangan', 'Body harness', 'Kedok las', 'Masker respirator', 'Earplug'];
  static const _opsiKendali = ['Barikade area', 'Fire watch', 'APAR siaga', 'LOTO terpasang', 'Gas test sebelum masuk', 'Ventilasi', 'Standby man'];
  final Set<String> _apd = {'Helm', 'Sepatu safety'};
  final Set<String> _kendali = {};

  Future<void> _pilihWaktu(bool mulai) async {
    final awal = mulai ? _mulai : _selesai;
    final d = await showDatePicker(context: context, initialDate: awal, firstDate: DateTime.now().subtract(const Duration(days: 1)), lastDate: DateTime.now().add(const Duration(days: 60)));
    if (d == null || !mounted) return;
    final t = await showTimePicker(context: context, initialTime: TimeOfDay.fromDateTime(awal));
    if (t == null) return;
    final hasil = DateTime(d.year, d.month, d.day, t.hour, t.minute);
    setState(() {
      if (mulai) {
        _mulai = hasil;
      } else {
        _selesai = hasil;
      }
    });
  }

  Future<void> _kirim() async {
    if (!_form.currentState!.validate()) return;
    if (!_selesai.isAfter(_mulai)) {
      showMsg(context, 'Waktu selesai harus setelah waktu mulai', error: true);
      return;
    }
    final pos = await LocationService.current(timeout: const Duration(seconds: 5));
    await SyncService.instance.enqueue('ptw', {
      'id': const Uuid().v4(),
      'jenis_pekerjaan': _jenis,
      'judul': _judul.text.trim(),
      'lokasi': _lokasi.text.trim(),
      'deskripsi': _desk.text.trim(),
      'kontraktor': _kontraktor.text.trim(),
      'jumlah_pekerja': int.tryParse(_jumlah.text) ?? 1,
      'mulai': _mulai.toUtc().toIso8601String(),
      'selesai': _selesai.toUtc().toIso8601String(),
      'apd': _apd.toList(),
      'pengendalian': _kendali.toList(),
      if (pos != null) 'latitude': LocationService.fmt(pos.latitude),
      if (pos != null) 'longitude': LocationService.fmt(pos.longitude),
    });
    if (!mounted) return;
    showMsg(context, 'PTW diajukan. Jangan mulai bekerja sebelum status Aktif.');
    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Ajukan PTW')),
      body: Form(
        key: _form,
        child: ListView(padding: const EdgeInsets.all(16), children: [
          DropdownButtonFormField<String>(
            initialValue: _jenis,
            decoration: const InputDecoration(labelText: 'Jenis pekerjaan'),
            items: jenisPtw.entries.map((e) => DropdownMenuItem(value: e.key, child: Text(e.value))).toList(),
            onChanged: (v) => setState(() => _jenis = v!),
          ),
          const SizedBox(height: 12),
          TextFormField(controller: _judul, decoration: const InputDecoration(labelText: 'Judul pekerjaan'),
              validator: (v) => (v ?? '').trim().isEmpty ? 'Wajib diisi' : null),
          const SizedBox(height: 12),
          TextFormField(controller: _lokasi, decoration: const InputDecoration(labelText: 'Lokasi'),
              validator: (v) => (v ?? '').trim().isEmpty ? 'Wajib diisi' : null),
          const SizedBox(height: 12),
          Row(children: [
            Expanded(child: OutlinedButton(onPressed: () => _pilihWaktu(true), child: Text('Mulai\n${fmtTanggal(_mulai.toIso8601String())}', textAlign: TextAlign.center))),
            const SizedBox(width: 10),
            Expanded(child: OutlinedButton(onPressed: () => _pilihWaktu(false), child: Text('Selesai\n${fmtTanggal(_selesai.toIso8601String())}', textAlign: TextAlign.center))),
          ]),
          const SizedBox(height: 12),
          Row(children: [
            Expanded(child: TextFormField(controller: _jumlah, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Jumlah pekerja'))),
            const SizedBox(width: 10),
            Expanded(child: TextFormField(controller: _kontraktor, decoration: const InputDecoration(labelText: 'Kontraktor'))),
          ]),
          const SizedBox(height: 12),
          TextFormField(controller: _desk, maxLines: 3, decoration: const InputDecoration(labelText: 'Uraian pekerjaan & potensi bahaya')),
          const SizedBox(height: 16),
          const Text('APD wajib', style: TextStyle(fontWeight: FontWeight.w600)),
          Wrap(spacing: 6, children: [
            for (final a in _opsiApd)
              FilterChip(label: Text(a), selected: _apd.contains(a), onSelected: (s) => setState(() => s ? _apd.add(a) : _apd.remove(a))),
          ]),
          const SizedBox(height: 12),
          const Text('Pengendalian', style: TextStyle(fontWeight: FontWeight.w600)),
          Wrap(spacing: 6, children: [
            for (final a in _opsiKendali)
              FilterChip(label: Text(a), selected: _kendali.contains(a), onSelected: (s) => setState(() => s ? _kendali.add(a) : _kendali.remove(a))),
          ]),
          const SizedBox(height: 24),
          FilledButton(onPressed: _kirim, child: const Text('Ajukan izin kerja')),
        ]),
      ),
    );
  }
}
