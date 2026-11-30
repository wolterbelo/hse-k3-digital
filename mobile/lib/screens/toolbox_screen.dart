import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../widgets/common.dart';

/// Toolbox meeting (safety talk sebelum kerja).
/// - Pekerja: lihat toolbox 24 jam terakhir lalu tekan "Saya hadir" sebagai daftar hadir digital.
/// - Pengawas / HSE: catat toolbox meeting baru langsung dari lapangan.
/// Layar ini butuh sinyal (data dibaca langsung dari server).
class ToolboxScreen extends StatefulWidget {
  const ToolboxScreen({super.key});
  @override
  State<ToolboxScreen> createState() => _ToolboxScreenState();
}

class _ToolboxScreenState extends State<ToolboxScreen> {
  List<dynamic> _items = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final data = await ApiService.instance.get('/toolbox/hari-ini/');
      if (mounted) setState(() => _items = data as List<dynamic>);
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.status == 0 ? 'Butuh sinyal untuk melihat toolbox meeting.' : e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _hadir(Map<String, dynamic> m) async {
    try {
      await ApiService.instance.post('/toolbox/${m['id']}/hadir/', {});
      if (mounted) showMsg(context, 'Kehadiran Anda tercatat');
      _load();
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.status == 0 ? 'Butuh sinyal untuk konfirmasi hadir.' : e.message, error: true);
    }
  }

  Future<void> _buat() async {
    final topik = TextEditingController();
    final lokasi = TextEditingController();
    final materi = TextEditingController();
    final bahaya = TextEditingController();
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Catat toolbox meeting'),
        content: SingleChildScrollView(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            TextField(controller: topik, decoration: const InputDecoration(labelText: 'Topik *')),
            TextField(controller: lokasi, decoration: const InputDecoration(labelText: 'Lokasi *')),
            TextField(controller: materi, maxLines: 3, decoration: const InputDecoration(labelText: 'Pesan keselamatan')),
            TextField(controller: bahaya, maxLines: 2, decoration: const InputDecoration(labelText: 'Bahaya pekerjaan hari ini')),
          ]),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Batal')),
          TextButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Simpan')),
        ],
      ),
    );
    if (ok != true) return;
    if (topik.text.trim().isEmpty || lokasi.text.trim().isEmpty) {
      if (mounted) showMsg(context, 'Topik dan lokasi wajib diisi.', error: true);
      return;
    }
    try {
      await ApiService.instance.post('/toolbox/', {
        'waktu': DateTime.now().toUtc().toIso8601String(),
        'topik': topik.text.trim(),
        'lokasi': lokasi.text.trim(),
        'materi': materi.text.trim(),
        'bahaya_hari_ini': bahaya.text.trim(),
      });
      if (mounted) showMsg(context, 'Toolbox meeting tersimpan. Peserta bisa konfirmasi hadir dari HP masing-masing.');
      _load();
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.status == 0 ? 'Butuh sinyal untuk menyimpan.' : e.message, error: true);
    }
  }

  @override
  Widget build(BuildContext context) {
    final isHse = ApiService.instance.isHse;
    return Scaffold(
      appBar: AppBar(title: const Text('Toolbox meeting')),
      floatingActionButton: isHse
          ? FloatingActionButton.extended(onPressed: _buat, icon: const Icon(Icons.add), label: const Text('Catat'))
          : null,
      body: RefreshIndicator(
        onRefresh: _load,
        child: _loading
            ? ListView(children: const [Padding(padding: EdgeInsets.all(32), child: Center(child: CircularProgressIndicator()))])
            : _error != null
                ? ListView(children: [Padding(padding: const EdgeInsets.all(32), child: Text(_error!, textAlign: TextAlign.center))])
                : _items.isEmpty
                    ? ListView(children: const [
                        Padding(
                          padding: EdgeInsets.all(32),
                          child: Text('Belum ada toolbox meeting dalam 24 jam terakhir.', textAlign: TextAlign.center),
                        ),
                      ])
                    : ListView.builder(
                        padding: const EdgeInsets.only(bottom: 80),
                        itemCount: _items.length,
                        itemBuilder: (_, i) {
                          final m = _items[i] as Map<String, dynamic>;
                          final hadir = m['saya_hadir'] == true;
                          return Card(
                            margin: const EdgeInsets.fromLTRB(12, 10, 12, 0),
                            child: Padding(
                              padding: const EdgeInsets.all(14),
                              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                                Text(m['topik'] ?? '', style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
                                const SizedBox(height: 4),
                                Text('${m['lokasi'] ?? ''}  ${fmtTanggal(m['waktu'] as String?)}',
                                    style: const TextStyle(color: Colors.black54)),
                                Text('Dipimpin ${m['pemimpin_nama'] ?? '-'}, ${m['jumlah_peserta']} hadir',
                                    style: const TextStyle(color: Colors.black54)),
                                if ((m['materi'] ?? '').toString().isNotEmpty) ...[
                                  const SizedBox(height: 8),
                                  Text(m['materi']),
                                ],
                                if ((m['bahaya_hari_ini'] ?? '').toString().isNotEmpty) ...[
                                  const SizedBox(height: 6),
                                  Text('Bahaya hari ini: ${m['bahaya_hari_ini']}',
                                      style: const TextStyle(fontWeight: FontWeight.w600)),
                                ],
                                const SizedBox(height: 10),
                                hadir
                                    ? const Row(children: [
                                        Icon(Icons.check_circle, color: Colors.green),
                                        SizedBox(width: 6),
                                        Text('Anda tercatat hadir'),
                                      ])
                                    : FilledButton.icon(
                                        onPressed: () => _hadir(m),
                                        icon: const Icon(Icons.how_to_reg),
                                        label: const Text('Saya hadir'),
                                      ),
                              ]),
                            ),
                          );
                        },
                      ),
      ),
    );
  }
}
