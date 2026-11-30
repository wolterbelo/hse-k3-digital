import 'package:flutter/material.dart';

import 'config.dart';
import 'screens/home_screen.dart';
import 'screens/login_screen.dart';
import 'screens/sos_aktif_screen.dart';
import 'services/api_service.dart';
import 'services/local_db.dart';
import 'services/push_service.dart';
import 'services/sync_service.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await ApiService.instance.init();
  await LocalDb.instance.init();
  await PushService.instance.init(); // aman bila Firebase belum dikonfigurasi
  PushService.instance.onBuka = (_) {
    if (SosAktifScreen.terbuka) return;
    PushService.instance.navigatorKey.currentState
        ?.push(MaterialPageRoute(builder: (_) => const SosAktifScreen()));
  };
  // daftarkan HP untuk push begitu ada koneksi ke server (dicoba ulang tiap sinkron)
  SyncService.instance.addListener(() {
    if (SyncService.instance.online) PushService.instance.daftarkan();
  });
  runApp(const HseApp());
}

class HseApp extends StatelessWidget {
  const HseApp({super.key});

  @override
  Widget build(BuildContext context) {
    final scheme = ColorScheme.fromSeed(
      seedColor: const Color(Warna.ink),
      primary: const Color(Warna.ink),
      secondary: const Color(Warna.kuning),
      error: const Color(Warna.merah),
      surface: Colors.white,
    );
    return MaterialApp(
      title: 'HSE K3 Digital',
      debugShowCheckedModeBanner: false,
      navigatorKey: PushService.instance.navigatorKey,
      theme: ThemeData(
        colorScheme: scheme,
        scaffoldBackgroundColor: const Color(Warna.beton),
        appBarTheme: const AppBarTheme(backgroundColor: Color(Warna.ink), foregroundColor: Colors.white),
        inputDecorationTheme: const InputDecorationTheme(
          border: OutlineInputBorder(),
          filled: true,
          fillColor: Colors.white,
        ),
        filledButtonTheme: FilledButtonThemeData(
          style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52), textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
        ),
      ),
      home: const _Gate(),
    );
  }
}

/// Arahkan ke login atau beranda sesuai status login.
class _Gate extends StatefulWidget {
  const _Gate();
  @override
  State<_Gate> createState() => _GateState();
}

class _GateState extends State<_Gate> {
  bool get loggedIn => ApiService.instance.isLoggedIn;

  @override
  void initState() {
    super.initState();
    if (loggedIn) {
      SyncService.instance.start();
      PushService.instance.daftarkan();
    }
  }

  @override
  Widget build(BuildContext context) {
    if (!loggedIn) {
      return LoginScreen(onLoggedIn: () {
        SyncService.instance.start();
        PushService.instance.daftarkan();
        setState(() {});
      });
    }
    return HomeScreen(onLogout: () async {
      await PushService.instance.lepas();
      SyncService.instance.stop();
      await LocalDb.instance.clearAll();
      await ApiService.instance.logout();
      setState(() {});
    });
  }
}
