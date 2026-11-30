import 'dart:convert';

import 'package:flutter/material.dart';

import '../config.dart';
import '../services/local_db.dart';
import '../services/sync_service.dart';
import '../widgets/common.dart';

/// Gabungan laporan yang masih di HP (outbox) + laporan dari server (cache).
class MyReportsScreen extends StatefulWidget {
  const MyReportsScreen({super.key});
  @override
  State<MyReportsScreen> createState() => _MyReportsScreenState();
}

class _MyReportsScreenState extends State<MyReportsScreen> {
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
    final server = await db.cache('incidents');
    final ids = server.map((e) => e['id']).toSet();
    final lokal = (await db.outbox(koleksi: 'incidents'))
        .where((r) => !ids.contains(r['id']))
        .map((r) {
      final p = jsonDecode(r['payload'] as String) as Map<String, dynamic>;
      return {
        ...p,
        'nomor': r['nomor'] ?? 'Belum bernomor',
        'status': r['status'] == 'ERROR' ? 'ERROR' : 'PENDING',
        'error': r['error'],
      };
    }).toList();
    if (mounted) setState(() => _items = [...lokal, ...server]);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Laporan saya')),
      body: Column(children: [
        const SyncBar(),
        Expanded(
          child: RefreshIndicator(
            onRefresh: SyncService.instance.syncNow,
            child: _items.isEmpty
                ? ListView(children: const [
                    Padding(
                      padding: EdgeInsets.all(32),
                      child: Text('Belum ada laporan. Setiap laporan bahaya membantu mencegah kecelakaan.',
                          textAlign: TextAlign.center),
                    ),
                  ])
                : ListView.separated(
                    itemCount: _items.length,
                    separatorBuilder: (_, __) => const Divider(height: 1),
                    itemBuilder: (_, i) {
                      final it = _items[i];
                      return ListTile(
                        tileColor: Colors.white,
                        title: Text(it['judul'] ?? '-', style: const TextStyle(fontWeight: FontWeight.w600)),
                        subtitle: Text(
                          '${it['nomor']}  ${kategoriInsiden[it['kategori']] ?? it['kategori']}\n'
                          '${fmtTanggal(it['waktu_kejadian'])}'
                          '${it['catatan_verifikasi'] != null && it['catatan_verifikasi'] != '' ? '\nHSE: ${it['catatan_verifikasi']}' : ''}'
                          '${it['error'] != null ? '\nGagal: ${it['error']}' : ''}',
                        ),
                        isThreeLine: true,
                        trailing: StatusChip(it['status'] ?? ''),
                        onLongPress: it['status'] == 'ERROR' ? SyncService.instance.retryErrors : null,
                      );
                    },
                  ),
          ),
        ),
      ]),
    );
  }
}
