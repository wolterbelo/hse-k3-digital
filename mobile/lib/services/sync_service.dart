import 'dart:async';
import 'dart:convert';

import 'package:connectivity_plus/connectivity_plus.dart';
import 'package:flutter/foundation.dart';

import '../config.dart';
import 'api_service.dart';
import 'local_db.dart';

/// Offline-First Sync.
///
/// 1. Semua data baru disimpan dulu ke outbox (SQLite) -> langsung "berhasil" bagi pengguna.
/// 2. push(): kirim outbox ke POST /api/sync/push/ (aman dikirim ulang / idempoten).
/// 3. Foto diunggah setelah data induknya dibuat di server.
/// 4. pull(): ambil perubahan dari GET /api/sync/pull/?since=... ke tabel cache.
/// Sinkron berjalan otomatis saat sinyal kembali, tiap 1 menit, dan saat ditarik manual.
class SyncService extends ChangeNotifier {
  SyncService._();
  static final SyncService instance = SyncService._();

  final _api = ApiService.instance;
  final _db = LocalDb.instance;

  bool online = true;
  bool syncing = false;
  int pending = 0;
  DateTime? lastSync;
  String? lastError;

  StreamSubscription? _connSub;
  Timer? _timer;

  Future<void> start() async {
    final status = await Connectivity().checkConnectivity();
    online = !status.contains(ConnectivityResult.none);
    _connSub ??= Connectivity().onConnectivityChanged.listen((r) {
      final now = !r.contains(ConnectivityResult.none);
      final kembali = now && !online;
      online = now;
      notifyListeners();
      if (kembali) syncNow(); // sinyal kembali -> langsung sinkron
    });
    _timer ??= Timer.periodic(AppConfig.intervalSinkron, (_) => syncNow());
    final ls = await _db.getKv('last_sync_local');
    if (ls != null) lastSync = DateTime.tryParse(ls);
    await refreshPending();
    syncNow();
  }

  void stop() {
    _connSub?.cancel();
    _timer?.cancel();
    _connSub = null;
    _timer = null;
  }

  Future<void> refreshPending() async {
    pending = await _db.pendingCount();
    notifyListeners();
  }

  /// Simpan data baru ke antrian lalu coba kirim segera.
  Future<void> enqueue(String koleksi, Map<String, dynamic> payload, {List<String> foto = const []}) async {
    await _db.addOutbox(koleksi, payload, foto: foto);
    await refreshPending();
    unawaited(syncNow());
  }

  Future<bool> syncNow() async {
    if (syncing || !_api.isLoggedIn) return false;
    syncing = true;
    lastError = null;
    notifyListeners();
    try {
      await _push();
      await _uploadPhotos();
      await _pull();
      lastSync = DateTime.now();
      await _db.setKv('last_sync_local', lastSync!.toIso8601String());
      online = true;
      return true;
    } on ApiException catch (e) {
      lastError = e.message;
      if (e.status == 0) online = false;
      return false;
    } catch (e) {
      lastError = e.toString();
      return false;
    } finally {
      syncing = false;
      await refreshPending();
    }
  }

  Future<void> _push() async {
    final rows = await _db.outbox(status: 'PENDING');
    if (rows.isEmpty) return;
    final body = <String, dynamic>{};
    for (final r in rows) {
      (body[r['koleksi'] as String] ??= <dynamic>[]).add(jsonDecode(r['payload'] as String));
    }
    final res = await _api.post('/sync/push/', body) as Map<String, dynamic>;
    for (final r in rows) {
      final list = (res[r['koleksi']] as List?) ?? [];
      final hasil = list.cast<Map<String, dynamic>>().firstWhere(
            (x) => x['id'] == r['id'],
            orElse: () => <String, dynamic>{},
          );
      if (hasil.isEmpty) continue;
      if (hasil['status'] == 'created' || hasil['status'] == 'exists') {
        final adaFoto = (jsonDecode(r['foto'] as String) as List).isNotEmpty;
        await _db.updateOutbox(r['id'] as String, {
          'status': adaFoto ? 'FOTO' : 'SYNCED',
          'nomor': hasil['nomor'],
          'error': null,
        });
      } else {
        await _db.updateOutbox(r['id'] as String, {'status': 'ERROR', 'error': jsonEncode(hasil['errors'])});
      }
    }
  }

  Future<void> _uploadPhotos() async {
    final rows = await _db.outbox(status: 'FOTO');
    for (final r in rows) {
      final files = (jsonDecode(r['foto'] as String) as List).cast<String>();
      final path = r['koleksi'] == 'inspections' ? '/inspections/${r['id']}/foto/' : '/incidents/${r['id']}/foto/';
      await _api.uploadFiles(path, files);
      await _db.updateOutbox(r['id'] as String, {'status': 'SYNCED'});
    }
  }

  Future<void> _pull() async {
    final since = await _db.getKv('server_time');
    final res = await _api.get('/sync/pull/', since != null ? {'since': since} : null) as Map<String, dynamic>;
    for (final k in ['incidents', 'ptw', 'inspections', 'capa', 'checklist_templates', 'jsa']) {
      await _db.upsertCache(k, (res[k] as List?) ?? []);
    }
    await _db.setKv('server_time', res['server_time'] as String);
  }

  /// Ulangi data yang gagal (mis. setelah diperbaiki di server).
  Future<void> retryErrors() async {
    for (final r in await _db.outbox(status: 'ERROR')) {
      await _db.updateOutbox(r['id'] as String, {'status': 'PENDING'});
    }
    await syncNow();
  }
}
