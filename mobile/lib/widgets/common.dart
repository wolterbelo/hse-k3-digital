import 'package:flutter/material.dart';

import '../config.dart';
import '../services/sync_service.dart';

/// Label status berwarna.
class StatusChip extends StatelessWidget {
  final String status;
  const StatusChip(this.status, {super.key});

  Color get _color {
    switch (status) {
      case 'SELESAI':
      case 'AKTIF':
      case 'TERVERIFIKASI':
      case 'SYNCED':
      case 'DISETUJUI':
        return const Color(Warna.hijau);
      case 'DITOLAK':
      case 'ERROR':
        return const Color(Warna.merah);
      case 'DIVERIFIKASI':
      case 'INVESTIGASI':
      case 'PROSES':
        return const Color(Warna.biru);
      default:
        return const Color(Warna.oranye);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(color: _color.withValues(alpha: 0.12), borderRadius: BorderRadius.circular(4)),
      child: Text(statusLabel[status] ?? status,
          style: TextStyle(color: _color, fontWeight: FontWeight.w600, fontSize: 12.5)),
    );
  }
}

/// Bar status sinkron: online/offline + jumlah data yang belum terkirim.
class SyncBar extends StatelessWidget {
  const SyncBar({super.key});

  @override
  Widget build(BuildContext context) {
    final s = SyncService.instance;
    return ListenableBuilder(
      listenable: s,
      builder: (context, _) {
        final offline = !s.online;
        final color = offline ? const Color(Warna.oranye) : const Color(Warna.hijau);
        String text;
        if (s.syncing) {
          text = 'Menyinkronkan data...';
        } else if (offline) {
          text = s.pending > 0
              ? 'Mode offline: ${s.pending} data tersimpan di HP, terkirim otomatis saat ada sinyal'
              : 'Mode offline: laporan tetap bisa dibuat';
        } else if (s.pending > 0) {
          text = '${s.pending} data menunggu terkirim';
        } else {
          text = s.lastSync == null ? 'Terhubung' : 'Tersinkron ${_jam(s.lastSync!)}';
        }
        return Material(
          color: color.withValues(alpha: 0.12),
          child: InkWell(
            onTap: s.syncing ? null : s.syncNow,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
              child: Row(children: [
                Icon(offline ? Icons.cloud_off : Icons.cloud_done, color: color, size: 20),
                const SizedBox(width: 10),
                Expanded(child: Text(text, style: TextStyle(color: color, fontWeight: FontWeight.w600))),
                if (s.syncing)
                  const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2))
                else
                  Icon(Icons.sync, color: color, size: 20),
              ]),
            ),
          ),
        );
      },
    );
  }

  static String _jam(DateTime d) =>
      '${d.hour.toString().padLeft(2, '0')}:${d.minute.toString().padLeft(2, '0')}';
}

String fmtTanggal(String? iso) {
  if (iso == null) return '-';
  final d = DateTime.tryParse(iso)?.toLocal();
  if (d == null) return '-';
  const bln = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
  return '${d.day} ${bln[d.month - 1]} ${d.hour.toString().padLeft(2, '0')}:${d.minute.toString().padLeft(2, '0')}';
}

void showMsg(BuildContext context, String msg, {bool error = false}) {
  ScaffoldMessenger.of(context).showSnackBar(SnackBar(
    content: Text(msg),
    backgroundColor: error ? const Color(Warna.merah) : const Color(Warna.ink),
  ));
}
