import 'package:flutter/material.dart';

import '../config.dart';
import '../services/api_service.dart';
import '../services/push_service.dart';
import '../services/sync_service.dart';
import '../widgets/common.dart';
import 'apd_screen.dart';
import 'capa_screen.dart';
import 'inspection_screen.dart';
import 'jsa_screen.dart';
import 'my_reports_screen.dart';
import 'ptw_screen.dart';
import 'report_hazard_screen.dart';
import 'sos_aktif_screen.dart';
import 'sos_screen.dart';
import 'toolbox_screen.dart';

class HomeScreen extends StatelessWidget {
  final VoidCallback onLogout;
  const HomeScreen({super.key, required this.onLogout});

  void _go(BuildContext context, Widget page) =>
      Navigator.of(context).push(MaterialPageRoute(builder: (_) => page));

  @override
  Widget build(BuildContext context) {
    final api = ApiService.instance;
    final user = api.user ?? {};
    return Scaffold(
      appBar: AppBar(
        title: const Text('HSE K3 Digital'),
        actions: [
          PopupMenuButton<String>(
            onSelected: (v) {
              if (v == 'server') _gantiServer(context);
              if (v == 'tes') _tesNotifikasi(context);
              if (v == 'logout') _keluar(context, onLogout);
            },
            itemBuilder: (_) => [
              const PopupMenuItem(value: 'server', child: Text('Pengaturan server')),
              if (api.isResponder) const PopupMenuItem(value: 'tes', child: Text('Tes notifikasi SOS')),
              const PopupMenuItem(value: 'logout', child: Text('Keluar')),
            ],
          ),
        ],
      ),
      body: Column(
        children: [
          const SyncBar(),
          Expanded(
            child: RefreshIndicator(
              onRefresh: SyncService.instance.syncNow,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  Text('Halo, ${user['nama'] ?? ''}',
                      style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700)),
                  Text('${user['role_display'] ?? ''}  ${user['departemen'] ?? ''}',
                      style: const TextStyle(color: Colors.black54)),
                  const SizedBox(height: 16),
                  _SosButton(onTap: () => _go(context, const SosScreen())),
                  const SizedBox(height: 16),
                  if (api.isResponder)
                    _Menu(
                      icon: Icons.notifications_active_outlined,
                      title: 'SOS aktif',
                      subtitle: 'Pantau, telepon, dan tangani panggilan darurat pekerja',
                      onTap: () => _go(context, const SosAktifScreen()),
                    ),
                  _Menu(
                    icon: Icons.report_problem_outlined,
                    title: 'Lapor bahaya',
                    subtitle: 'Kondisi/tindakan tidak aman, near miss, kecelakaan',
                    onTap: () => _go(context, const ReportHazardScreen()),
                  ),
                  _Menu(
                    icon: Icons.list_alt,
                    title: 'Laporan saya',
                    subtitle: 'Lihat status tindak lanjut dari tim HSE',
                    onTap: () => _go(context, const MyReportsScreen()),
                  ),
                  _Menu(
                    icon: Icons.assignment_turned_in_outlined,
                    title: 'Izin kerja (PTW)',
                    subtitle: 'Ajukan & pantau izin pekerjaan berbahaya',
                    onTap: () => _go(context, const PtwScreen()),
                  ),
                  _Menu(
                    icon: Icons.format_list_numbered,
                    title: 'JSA',
                    subtitle: api.role == 'HSE_OFFICER' || api.role == 'ADMIN'
                        ? 'Buat & setujui analisis keselamatan pekerjaan'
                        : 'Uraikan langkah kerja, bahaya & pengendaliannya',
                    onTap: () => _go(context, const JsaScreen()),
                  ),
                  _Menu(
                    icon: Icons.build_circle_outlined,
                    title: 'Tindakan perbaikan',
                    subtitle: 'CAPA yang ditugaskan kepada saya',
                    onTap: () => _go(context, const CapaScreen()),
                  ),
                  _Menu(
                    icon: Icons.groups_outlined,
                    title: 'Toolbox meeting',
                    subtitle: api.isHse ? 'Catat safety talk & daftar hadir' : 'Konfirmasi kehadiran safety talk hari ini',
                    onTap: () => _go(context, const ToolboxScreen()),
                  ),
                  _Menu(
                    icon: Icons.health_and_safety_outlined,
                    title: 'APD saya',
                    subtitle: 'Tanda terima & jadwal penggantian APD',
                    onTap: () => _go(context, const ApdScreen()),
                  ),
                  if (api.isHse)
                    _Menu(
                      icon: Icons.fact_check_outlined,
                      title: 'Inspeksi',
                      subtitle: 'Checklist APAR, APD, housekeeping, mesin',
                      onTap: () => _go(context, const InspectionScreen()),
                    ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Ganti alamat server tanpa harus keluar (data offline tetap aman).
Future<void> _gantiServer(BuildContext context) async {
  final c = TextEditingController(text: ApiService.instance.baseUrl);
  final ok = await showDialog<bool>(
    context: context,
    builder: (ctx) => AlertDialog(
      title: const Text('Alamat server'),
      content: TextField(controller: c, decoration: const InputDecoration(hintText: 'http://192.168.1.10:8000')),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Batal')),
        TextButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Simpan')),
      ],
    ),
  );
  if (ok != true || c.text.trim().isEmpty) return;
  await ApiService.instance.setBaseUrl(c.text);
  if (context.mounted) showMsg(context, 'Server disimpan: ${ApiService.instance.baseUrl}');
  await SyncService.instance.syncNow();
}

Future<void> _tesNotifikasi(BuildContext context) async {
  showMsg(context, 'Mengirim notifikasi uji...');
  final hasil = await PushService.instance.tes();
  if (context.mounted) showMsg(context, hasil, error: hasil.startsWith('Gagal') || hasil.startsWith('Push belum'));
}

/// Keluar menghapus data di HP, termasuk laporan yang belum terkirim: minta konfirmasi dulu.
Future<void> _keluar(BuildContext context, VoidCallback onLogout) async {
  final pending = SyncService.instance.pending;
  if (pending > 0) {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Masih ada data belum terkirim'),
        content: Text('$pending data di HP ini belum terkirim ke server. Bila keluar sekarang, data tersebut '
            'AKAN TERHAPUS.\n\nSambungkan ke server dulu (cek Pengaturan server), tunggu sampai terkirim, '
            'baru keluar.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Batal')),
          TextButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Tetap keluar & hapus', style: TextStyle(color: Color(Warna.merah))),
          ),
        ],
      ),
    );
    if (ok != true) return;
  }
  onLogout();
}

class _SosButton extends StatelessWidget {
  final VoidCallback onTap;
  const _SosButton({required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Material(
      color: const Color(Warna.merah),
      borderRadius: BorderRadius.circular(8),
      child: InkWell(
        borderRadius: BorderRadius.circular(8),
        onTap: onTap,
        child: const Padding(
          padding: EdgeInsets.symmetric(vertical: 22, horizontal: 20),
          child: Row(children: [
            Icon(Icons.sos, color: Colors.white, size: 40),
            SizedBox(width: 16),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('DARURAT', style: TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w800)),
                Text('Kirim lokasi & panggil bantuan tim HSE', style: TextStyle(color: Colors.white)),
              ]),
            ),
          ]),
        ),
      ),
    );
  }
}

class _Menu extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;
  const _Menu({required this.icon, required this.title, required this.subtitle, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 0,
      margin: const EdgeInsets.only(bottom: 10),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8), side: const BorderSide(color: Color(0xFFD5D9D4))),
      child: ListTile(
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
        leading: Icon(icon, size: 32, color: const Color(Warna.ink)),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 17)),
        subtitle: Text(subtitle),
        trailing: const Icon(Icons.chevron_right),
        onTap: onTap,
      ),
    );
  }
}
