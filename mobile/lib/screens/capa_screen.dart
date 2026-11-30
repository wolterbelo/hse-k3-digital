import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../services/local_db.dart';
import '../services/sync_service.dart';
import '../widgets/bukti_sheet.dart';
import '../widgets/common.dart';

/// Tindakan perbaikan yang ditugaskan ke saya. Data dibaca dari cache (bisa offline),
/// tombol "Lapor selesai" butuh sinyal.
class CapaScreen extends StatefulWidget {
  const CapaScreen({super.key});
  @override
  State<CapaScreen> createState() => _CapaScreenState();
}

class _CapaScreenState extends State<CapaScreen> {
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
    final me = ApiService.instance.user?['id'];
    final all = await LocalDb.instance.cache('capa');
    final mine = all.where((c) => c['pic'] == me).toList()
      ..sort((a, b) => (a['tenggat'] ?? '').compareTo(b['tenggat'] ?? ''));
    if (mounted) setState(() => _items = mine);
  }

  Future<void> _aksi(Map<String, dynamic> c, String aksi) async {
    BuktiDipilih? bukti;
    if (aksi == 'selesai') {
      // lapor selesai WAJIB foto bukti; tanpa foto status tidak berubah
      bukti = await mintaBukti(
        context,
        judul: 'Lapor selesai ${c['nomor'] ?? ''}',
        penjelasan: 'Foto kondisi sesudah perbaikan, atau foto dokumen bukti (nota, berita acara, daftar hadir).',
        labelCatatan: 'Apa yang sudah dikerjakan',
        catatanWajib: true,
        tombol: 'Unggah & lapor selesai',
      );
      if (bukti == null) return;
    }
    try {
      if (bukti != null) {
        await ApiService.instance.postBukti('/capa/${c['id']}/selesai/', bukti.path, fields: {'catatan': bukti.catatan});
      } else {
        await ApiService.instance.post('/capa/${c['id']}/$aksi/', {'catatan': ''});
      }
      await SyncService.instance.syncNow();
      if (mounted) showMsg(context, aksi == 'mulai' ? 'Ditandai sedang dikerjakan' : 'Dilaporkan selesai, menunggu verifikasi HSE');
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.status == 0 ? 'Butuh sinyal untuk memperbarui CAPA.' : e.message, error: true);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Tindakan perbaikan')),
      body: Column(children: [
        const SyncBar(),
        Expanded(
          child: RefreshIndicator(
            onRefresh: SyncService.instance.syncNow,
            child: _items.isEmpty
                ? ListView(children: const [
                    Padding(padding: EdgeInsets.all(32), child: Text('Tidak ada tindakan perbaikan untuk Anda.', textAlign: TextAlign.center)),
                  ])
                : ListView.builder(
                    itemCount: _items.length,
                    itemBuilder: (_, i) {
                      final c = _items[i];
                      final terlambat = c['terlambat'] == true;
                      return Card(
                        margin: const EdgeInsets.fromLTRB(12, 10, 12, 0),
                        child: Padding(
                          padding: const EdgeInsets.all(14),
                          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                            Row(children: [
                              Expanded(child: Text(c['judul'] ?? '', style: const TextStyle(fontWeight: FontWeight.w700))),
                              StatusChip(c['status'] ?? ''),
                            ]),
                            const SizedBox(height: 4),
                            Text(c['tindakan'] ?? ''),
                            const SizedBox(height: 4),
                            Text('${c['nomor']}  Tenggat ${c['tenggat']}${terlambat ? '  TERLAMBAT' : ''}',
                                style: TextStyle(color: terlambat ? Colors.red.shade800 : Colors.black54, fontWeight: terlambat ? FontWeight.w700 : null)),
                            if (c['status'] == 'TERBUKA' || c['status'] == 'PROSES')
                              Padding(
                                padding: const EdgeInsets.only(top: 8),
                                child: Row(children: [
                                  if (c['status'] == 'TERBUKA')
                                    TextButton(onPressed: () => _aksi(c, 'mulai'), child: const Text('Mulai kerjakan')),
                                  TextButton(onPressed: () => _aksi(c, 'selesai'), child: const Text('Lapor selesai')),
                                ]),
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
