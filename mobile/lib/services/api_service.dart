import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../config.dart';

class ApiException implements Exception {
  final int status;
  final String message;
  ApiException(this.status, this.message);
  @override
  String toString() => message;
}

/// Pembungkus REST API backend Django. Menyimpan token JWT di SharedPreferences
/// dan memperbarui token otomatis bila kadaluarsa.
class ApiService {
  ApiService._();
  static final ApiService instance = ApiService._();

  late SharedPreferences _prefs;
  Map<String, dynamic>? user;

  Future<void> init() async {
    _prefs = await SharedPreferences.getInstance();
    final raw = _prefs.getString('user');
    if (raw != null) user = jsonDecode(raw) as Map<String, dynamic>;
  }

  String get baseUrl => _prefs.getString('base_url') ?? AppConfig.defaultBaseUrl;
  Future<void> setBaseUrl(String url) => _prefs.setString('base_url', url.trim().replaceAll(RegExp(r'/+$'), ''));

  bool get isLoggedIn => _prefs.getString('access') != null && user != null;
  String get role => (user?['role'] ?? '') as String;
  bool get isHse => ['PENGAWAS', 'HSE_OFFICER', 'ADMIN'].contains(role);

  /// Tim tanggap darurat yang menerima SOS: Pengawas, HSE Officer, Manajemen, Admin.
  bool get isResponder => isHse || role == 'MANAJEMEN';

  Uri _uri(String path, [Map<String, String>? query]) =>
      Uri.parse('$baseUrl/api$path').replace(queryParameters: query);

  Map<String, String> _headers({bool json = true}) {
    final h = <String, String>{};
    if (json) h['Content-Type'] = 'application/json';
    final t = _prefs.getString('access');
    if (t != null) h['Authorization'] = 'Bearer $t';
    return h;
  }

  Future<void> login(String username, String password) async {
    final http.Response res;
    try {
      res = await http
          .post(_uri('/auth/login/'),
              headers: {'Content-Type': 'application/json'},
              body: jsonEncode({'username': username, 'password': password}))
          .timeout(const Duration(seconds: 15));
    } on SocketException {
      throw ApiException(0, 'Tidak ada koneksi ke server.');
    } on TimeoutException {
      throw ApiException(0, 'Server tidak merespon.');
    } on http.ClientException {
      throw ApiException(0, 'Tidak ada koneksi ke server.');
    }
    if (res.statusCode != 200) {
      throw ApiException(res.statusCode, 'Username atau password salah.');
    }
    final data = jsonDecode(res.body) as Map<String, dynamic>;
    await _prefs.setString('access', data['access']);
    await _prefs.setString('refresh', data['refresh']);
    user = data['user'] as Map<String, dynamic>;
    await _prefs.setString('user', jsonEncode(user));
  }

  Future<void> logout() async {
    await _prefs.remove('access');
    await _prefs.remove('refresh');
    await _prefs.remove('user');
    user = null;
  }

  Future<bool> _refresh() async {
    final r = _prefs.getString('refresh');
    if (r == null) return false;
    final http.Response res;
    try {
      res = await http
          .post(_uri('/auth/refresh/'),
              headers: {'Content-Type': 'application/json'}, body: jsonEncode({'refresh': r}))
          .timeout(const Duration(seconds: 15));
    } catch (_) {
      return false; // tidak ada sinyal: coba lagi di sinkron berikutnya
    }
    if (res.statusCode != 200) return false;
    final data = jsonDecode(res.body) as Map<String, dynamic>;
    await _prefs.setString('access', data['access']);
    if (data['refresh'] != null) await _prefs.setString('refresh', data['refresh']);
    return true;
  }

  Future<dynamic> _send(Future<http.Response> Function() call, {bool retry = true}) async {
    http.Response res;
    try {
      res = await call().timeout(const Duration(seconds: 20));
    } on SocketException {
      throw ApiException(0, 'Tidak ada koneksi ke server.');
    } on TimeoutException {
      throw ApiException(0, 'Server tidak merespon.');
    } on http.ClientException {
      throw ApiException(0, 'Tidak ada koneksi ke server.');
    }
    if (res.statusCode == 401 && retry && await _refresh()) {
      return _send(call, retry: false);
    }
    final body = res.body.isEmpty ? null : jsonDecode(utf8.decode(res.bodyBytes));
    if (res.statusCode >= 400) {
      final msg = body is Map && body['detail'] != null ? body['detail'].toString() : body.toString();
      throw ApiException(res.statusCode, msg);
    }
    return body;
  }

  Future<dynamic> get(String path, [Map<String, String>? query]) =>
      _send(() => http.get(_uri(path, query), headers: _headers()));

  Future<dynamic> post(String path, Map<String, dynamic> body) =>
      _send(() => http.post(_uri(path), headers: _headers(), body: jsonEncode(body)));

  Future<dynamic> delete(String path) => _send(() => http.delete(_uri(path), headers: _headers()));

  Future<dynamic> patch(String path, Map<String, dynamic> body) =>
      _send(() => http.patch(_uri(path), headers: _headers(), body: jsonEncode(body)));

  /// Kirim aksi + satu file bukti (multipart), mis. tutup PTW, lapor selesai CAPA, setujui JSA.
  /// Server menolak (status tidak berubah) bila file tidak ikut.
  Future<dynamic> postBukti(String path, String filePath, {Map<String, String> fields = const {}, String field = 'bukti'}) {
    return _send(() async {
      final req = http.MultipartRequest('POST', _uri(path))..headers.addAll(_headers(json: false));
      req.fields.addAll(fields);
      req.files.add(await http.MultipartFile.fromPath(field, filePath));
      return http.Response.fromStream(await req.send());
    });
  }

  /// Upload foto (multipart). field = 'file'
  Future<dynamic> uploadFiles(String path, List<String> filePaths) {
    return _send(() async {
      final req = http.MultipartRequest('POST', _uri(path))..headers.addAll(_headers(json: false));
      for (final p in filePaths) {
        if (File(p).existsSync()) req.files.add(await http.MultipartFile.fromPath('file', p));
      }
      return http.Response.fromStream(await req.send());
    });
  }
}
