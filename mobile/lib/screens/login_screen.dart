import 'package:flutter/material.dart';

import '../config.dart';
import '../services/api_service.dart';
import '../widgets/common.dart';

class LoginScreen extends StatefulWidget {
  final VoidCallback onLoggedIn;
  const LoginScreen({super.key, required this.onLoggedIn});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _user = TextEditingController();
  final _pass = TextEditingController();
  bool _busy = false;
  String? _error;

  Future<void> _login() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await ApiService.instance.login(_user.text.trim(), _pass.text);
      widget.onLoggedIn();
    } on ApiException catch (e) {
      setState(() => _error = e.status == 0 ? 'Server tidak terjangkau. Periksa alamat server & koneksi.' : e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _server() async {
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
    if (ok == true) {
      await ApiService.instance.setBaseUrl(c.text);
      if (mounted) showMsg(context, 'Server disimpan: ${ApiService.instance.baseUrl}');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(24),
          children: [
            const SizedBox(height: 32),
            Container(height: 10, decoration: _hazardStripe()),
            const SizedBox(height: 24),
            const Text('HSE K3 Digital', style: TextStyle(fontSize: 30, fontWeight: FontWeight.w700)),
            const SizedBox(height: 6),
            const Text('Laporkan bahaya sebelum menjadi kecelakaan.', style: TextStyle(fontSize: 16)),
            const SizedBox(height: 32),
            if (_error != null)
              Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Text(_error!, style: const TextStyle(color: Color(Warna.merah))),
              ),
            TextField(controller: _user, decoration: const InputDecoration(labelText: 'Username')),
            const SizedBox(height: 12),
            TextField(
              controller: _pass,
              obscureText: true,
              decoration: const InputDecoration(labelText: 'Password'),
              onSubmitted: (_) => _login(),
            ),
            const SizedBox(height: 20),
            FilledButton(onPressed: _busy ? null : _login, child: Text(_busy ? 'Memeriksa...' : 'Masuk')),
            const SizedBox(height: 12),
            TextButton.icon(onPressed: _server, icon: const Icon(Icons.dns_outlined), label: const Text('Pengaturan server')),
          ],
        ),
      ),
    );
  }

  BoxDecoration _hazardStripe() => const BoxDecoration(
        gradient: LinearGradient(
          colors: [Color(Warna.kuning), Color(Warna.kuning), Color(Warna.ink), Color(Warna.ink)],
          stops: [0, 0.5, 0.5, 1],
          tileMode: TileMode.repeated,
          begin: Alignment(-1, -1),
          end: Alignment(-0.92, 1),
        ),
      );
}
