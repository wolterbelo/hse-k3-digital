import 'dart:convert';

import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

/// Database lokal SQLite di HP.
///
/// Tabel:
///  outbox : antrian data buatan pengguna yang belum terkirim ke server
///           (laporan bahaya, PTW, inspeksi, SOS). Tetap aman walau aplikasi ditutup.
///  cache  : salinan data dari server (status laporan, PTW, CAPA, template checklist)
///           agar tetap bisa dibuka tanpa sinyal.
///  kv     : penyimpanan kecil, mis. waktu sinkron terakhir.
class LocalDb {
  LocalDb._();
  static final LocalDb instance = LocalDb._();
  late Database db;

  Future<void> init() async {
    final path = p.join(await getDatabasesPath(), 'hse_k3.db');
    db = await openDatabase(path, version: 1, onCreate: (d, v) async {
      await d.execute('''
        CREATE TABLE outbox (
          id TEXT PRIMARY KEY,
          koleksi TEXT NOT NULL,
          payload TEXT NOT NULL,
          foto TEXT NOT NULL DEFAULT '[]',
          status TEXT NOT NULL DEFAULT 'PENDING',  -- PENDING | FOTO | SYNCED | ERROR
          nomor TEXT,
          error TEXT,
          created_at TEXT NOT NULL
        )''');
      await d.execute('''
        CREATE TABLE cache (
          koleksi TEXT NOT NULL,
          id TEXT NOT NULL,
          data TEXT NOT NULL,
          updated_at TEXT,
          PRIMARY KEY (koleksi, id)
        )''');
      await d.execute('CREATE TABLE kv (k TEXT PRIMARY KEY, v TEXT)');
    });
  }

  // ---------- outbox ----------
  Future<void> addOutbox(String koleksi, Map<String, dynamic> payload, {List<String> foto = const []}) async {
    await db.insert('outbox', {
      'id': payload['id'],
      'koleksi': koleksi,
      'payload': jsonEncode(payload),
      'foto': jsonEncode(foto),
      'status': 'PENDING',
      'created_at': DateTime.now().toIso8601String(),
    });
  }

  Future<List<Map<String, dynamic>>> outbox({String? status, String? koleksi}) async {
    final where = <String>[];
    final args = <Object>[];
    if (status != null) {
      where.add('status = ?');
      args.add(status);
    }
    if (koleksi != null) {
      where.add('koleksi = ?');
      args.add(koleksi);
    }
    return db.query('outbox',
        where: where.isEmpty ? null : where.join(' AND '), whereArgs: args, orderBy: 'created_at DESC');
  }

  Future<void> updateOutbox(String id, Map<String, Object?> values) =>
      db.update('outbox', values, where: 'id = ?', whereArgs: [id]);

  Future<int> pendingCount() async {
    final r = await db.rawQuery("SELECT COUNT(*) AS n FROM outbox WHERE status IN ('PENDING','FOTO')");
    return (r.first['n'] as int?) ?? 0;
  }

  // ---------- cache ----------
  Future<void> upsertCache(String koleksi, List<dynamic> rows) async {
    final batch = db.batch();
    for (final r in rows) {
      batch.insert(
        'cache',
        {'koleksi': koleksi, 'id': r['id'], 'data': jsonEncode(r), 'updated_at': r['updated_at']},
        conflictAlgorithm: ConflictAlgorithm.replace,
      );
    }
    await batch.commit(noResult: true);
  }

  Future<void> deleteCache(String koleksi, String id) =>
      db.delete('cache', where: 'koleksi = ? AND id = ?', whereArgs: [koleksi, id]);

  Future<List<Map<String, dynamic>>> cache(String koleksi) async {
    final rows = await db.query('cache', where: 'koleksi = ?', whereArgs: [koleksi], orderBy: 'updated_at DESC');
    return rows.map((r) => jsonDecode(r['data'] as String) as Map<String, dynamic>).toList();
  }

  // ---------- kv ----------
  Future<String?> getKv(String k) async {
    final r = await db.query('kv', where: 'k = ?', whereArgs: [k]);
    return r.isEmpty ? null : r.first['v'] as String?;
  }

  Future<void> setKv(String k, String v) =>
      db.insert('kv', {'k': k, 'v': v}, conflictAlgorithm: ConflictAlgorithm.replace);

  Future<void> clearAll() async {
    await db.delete('outbox');
    await db.delete('cache');
    await db.delete('kv');
  }
}
