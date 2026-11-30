import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';

import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';

import 'api_service.dart';

/// Kanal notifikasi Android. ID harus sama dengan backend (apps/notifications/providers.py).
/// SOS memakai jalur suara ALARM: tetap berbunyi walau HP dalam mode getar/senyap,
/// dengan volume alarm (bukan volume notifikasi). Pengaturan kanal Android tidak bisa diubah
/// setelah dibuat, jadi perubahan suara = ID kanal baru (dulu 'sos_darurat').
const AndroidNotificationChannel kanalSos = AndroidNotificationChannel(
  'sos_alarm',
  'SOS Darurat',
  description: 'Panggilan SOS dari pekerja. Berbunyi seperti alarm walau HP mode getar atau aplikasi ditutup.',
  importance: Importance.max,
  playSound: true,
  enableVibration: true,
  audioAttributesUsage: AudioAttributesUsage.alarm,
);
const String kanalSosLama = 'sos_darurat';

const AndroidNotificationChannel kanalUmum = AndroidNotificationChannel(
  'umum',
  'Notifikasi umum',
  description: 'Laporan, PTW, CAPA, APD, dan pengingat lain.',
  importance: Importance.high,
);

/// ID notifikasi alarm SOS. Tiap SOS dibedakan lewat tag "sosalert-<id>", jadi siaran ulang
/// (eskalasi) untuk SOS yang sama menimpa notifikasinya dan alarm berbunyi lagi.
const int idAlarmSos = 7001;
const String aksiMatikanAlarm = 'matikan_alarm';

/// Notification.FLAG_INSISTENT: suara diulang terus sampai notifikasi ditutup / direspon.
const int _flagInsistent = 4;

const AndroidInitializationSettings _ikon = AndroidInitializationSettings('@mipmap/ic_launcher');

String tagSos(Map<String, dynamic> d) => '${d['tipe'] ?? 'sos'}-${d['id'] ?? ''}';

/// Tampilkan alarm SOS: berbunyi berulang dengan suara alarm, tidak bisa digeser,
/// berhenti saat diketuk, tombol "Matikan alarm" ditekan, atau SOS ditangani orang lain.
Future<void> tampilkanAlarmSos(FlutterLocalNotificationsPlugin local, Map<String, dynamic> d) async {
  final judul = (d['judul'] ?? 'SOS').toString();
  final pesan = (d['pesan'] ?? '').toString();
  await local.show(
    idAlarmSos,
    judul,
    pesan,
    NotificationDetails(
      android: AndroidNotificationDetails(
        kanalSos.id,
        kanalSos.name,
        channelDescription: kanalSos.description,
        importance: Importance.max,
        priority: Priority.max,
        category: AndroidNotificationCategory.alarm,
        audioAttributesUsage: AudioAttributesUsage.alarm,
        visibility: NotificationVisibility.public,
        fullScreenIntent: true, // tampil di atas layar kunci bila HP mengizinkan
        ongoing: true, // tidak bisa digeser; harus diketuk atau "Matikan alarm"
        autoCancel: true, // diketuk = membuka layar SOS aktif + alarm berhenti
        tag: tagSos(d),
        additionalFlags: Int32List.fromList(<int>[_flagInsistent]),
        styleInformation: BigTextStyleInformation(pesan),
        actions: const <AndroidNotificationAction>[
          AndroidNotificationAction(aksiMatikanAlarm, 'Matikan alarm',
              showsUserInterface: true, cancelNotification: true),
        ],
      ),
    ),
    payload: jsonEncode(d),
  );
}

/// Dipanggil Android saat pesan masuk ketika aplikasi di latar belakang / tertutup.
/// SOS dikirim server sebagai pesan data, jadi alarmnya ditampilkan sendiri di sini.
/// Pesan lain (laporan, CAPA, "SOS ditangani") sudah ditampilkan sistem.
@pragma('vm:entry-point')
Future<void> pesanLatarBelakang(RemoteMessage message) async {
  await Firebase.initializeApp();
  final d = message.data;
  final darurat = d['prioritas'] == 'DARURAT';
  final sosDitangani = !darurat && d['tipe'] == 'sosalert';
  if (!darurat && !sosDitangani) return;
  final local = FlutterLocalNotificationsPlugin();
  await local.initialize(const InitializationSettings(android: _ikon));
  if (darurat) {
    final android = local.resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
    await android?.createNotificationChannel(kanalSos);
    await tampilkanAlarmSos(local, d);
  } else {
    await local.cancel(idAlarmSos, tag: tagSos(d)); // orang lain sudah menangani SOS ini
  }
}

/// Push notification lewat Firebase Cloud Messaging.
/// Bila Firebase belum dikonfigurasi (google-services.json belum ada), aplikasi tetap jalan normal
/// tanpa push, dan alasannya tersimpan di [alasanNonaktif].
class PushService {
  PushService._();
  static final PushService instance = PushService._();

  final GlobalKey<NavigatorState> navigatorKey = GlobalKey<NavigatorState>();
  final FlutterLocalNotificationsPlugin _local = FlutterLocalNotificationsPlugin();

  bool aktif = false;
  bool _terdaftar = false;
  String? alasanNonaktif;
  StreamSubscription<String>? _refreshSub;

  /// Diisi main.dart: membuka layar SOS aktif saat notifikasi SOS diketuk.
  void Function(Map<String, dynamic> data)? onBuka;

  Future<void> init() async {
    try {
      await Firebase.initializeApp();
    } catch (e) {
      alasanNonaktif = 'Firebase belum dikonfigurasi: $e';
      debugPrint(alasanNonaktif);
      return;
    }
    FirebaseMessaging.onBackgroundMessage(pesanLatarBelakang);

    final android = _local.resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
    await android?.deleteNotificationChannel(kanalSosLama); // kanal lama tanpa suara alarm
    await android?.createNotificationChannel(kanalSos);
    await android?.createNotificationChannel(kanalUmum);
    await _local.initialize(
      const InitializationSettings(android: _ikon),
      onDidReceiveNotificationResponse: _responNotifikasi,
    );

    FirebaseMessaging.onMessage.listen(_tampilkanSaatTerbuka);
    FirebaseMessaging.onMessageOpenedApp.listen((m) => _buka(m.data));
    final awal = await FirebaseMessaging.instance.getInitialMessage();
    if (awal != null) {
      Future.delayed(const Duration(milliseconds: 800), () => _buka(awal.data));
    }
    // aplikasi dibuka dari alarm SOS (diketuk / "Matikan alarm") saat aplikasi tertutup
    final peluncur = await _local.getNotificationAppLaunchDetails();
    final r = peluncur?.notificationResponse;
    if (peluncur?.didNotificationLaunchApp == true && r != null) {
      Future.delayed(const Duration(milliseconds: 800), () => _responNotifikasi(r));
    }
    aktif = true;
  }

  void _responNotifikasi(NotificationResponse r) {
    final p = r.payload;
    if (p == null || p.isEmpty) return;
    final d = jsonDecode(p) as Map<String, dynamic>;
    if (r.actionId == aksiMatikanAlarm) _local.cancel(idAlarmSos, tag: tagSos(d));
    _buka(d);
  }

  /// Hentikan bunyi alarm SOS. [sosId] kosong = semua alarm SOS yang sedang berbunyi.
  Future<void> hentikanAlarm({String? sosId}) async {
    if (!aktif) return;
    if (sosId != null) {
      await _local.cancel(idAlarmSos, tag: 'sosalert-$sosId');
      return;
    }
    try {
      for (final n in await _local.getActiveNotifications()) {
        if (n.id == idAlarmSos) await _local.cancel(idAlarmSos, tag: n.tag);
      }
    } catch (_) {}
  }

  /// Saat aplikasi sedang terbuka Android tidak menampilkan notifikasi FCM, jadi ditampilkan sendiri.
  Future<void> _tampilkanSaatTerbuka(RemoteMessage m) async {
    final d = m.data;
    if (d['prioritas'] == 'DARURAT') {
      await tampilkanAlarmSos(_local, d);
      if (d['tipe'] == 'sosalert') _buka(d); // langsung tampilkan layar SOS aktif
      return;
    }
    if (d['tipe'] == 'sosalert') await hentikanAlarm(sosId: d['id']?.toString()); // SOS ditangani orang lain
    final n = m.notification;
    if (n == null) return;
    await _local.show(
      m.messageId?.hashCode ?? DateTime.now().millisecondsSinceEpoch ~/ 1000,
      n.title,
      n.body,
      NotificationDetails(
        android: AndroidNotificationDetails(
          kanalUmum.id,
          kanalUmum.name,
          channelDescription: kanalUmum.description,
          importance: kanalUmum.importance,
          priority: Priority.high,
          styleInformation: BigTextStyleInformation(n.body ?? ''),
        ),
      ),
      payload: jsonEncode(d),
    );
  }

  void _buka(Map<String, dynamic> data) {
    if (data['tipe'] == 'sosalert' && onBuka != null) onBuka!(data);
  }

  /// Daftarkan HP ini ke akun yang sedang login. Aman dipanggil berulang (hanya sekali yang dikirim).
  Future<void> daftarkan() async {
    if (!aktif || _terdaftar || !ApiService.instance.isLoggedIn) return;
    try {
      await FirebaseMessaging.instance.requestPermission(alert: true, badge: true, sound: true);
      final token = await FirebaseMessaging.instance.getToken();
      if (token == null) return;
      await ApiService.instance.post('/auth/push-token/', {'token': token});
      _terdaftar = true;
      _refreshSub ??= FirebaseMessaging.instance.onTokenRefresh.listen((t) async {
        if (!ApiService.instance.isLoggedIn) return;
        try {
          await ApiService.instance.post('/auth/push-token/', {'token': t});
        } catch (_) {}
      });
    } catch (e) {
      debugPrint('Gagal mendaftarkan push: $e'); // dicoba lagi saat sinkron berikutnya
    }
  }

  /// Dipanggil sebelum keluar agar HP ini tidak lagi menerima notifikasi akun tersebut.
  Future<void> lepas() async {
    _terdaftar = false;
    if (!aktif) return;
    try {
      await ApiService.instance.delete('/auth/push-token/');
    } catch (_) {}
  }

  /// Minta server mengirim notifikasi uji ke HP ini. Mengembalikan pesan untuk ditampilkan.
  Future<String> tes({bool darurat = true}) async {
    if (!aktif) return 'Push belum aktif di aplikasi ini. ${alasanNonaktif ?? ''}';
    _terdaftar = false;
    await daftarkan();
    try {
      await ApiService.instance.post('/auth/push-token/tes/', {'darurat': darurat});
      return 'Notifikasi uji dikirim. Seharusnya berbunyi dalam beberapa detik.';
    } on ApiException catch (e) {
      return 'Gagal: ${e.message}';
    }
  }
}
