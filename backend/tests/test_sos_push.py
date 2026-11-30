"""Notifikasi SOS ke HP tim tanggap darurat: pendaftaran token, isi pesan FCM, eskalasi, kabar sudah ditangani."""
from datetime import timedelta
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone

from apps.emergency.models import SOSAlert
from apps.notifications.models import Notification
from apps.notifications.providers import KANAL_SOS, KANAL_UMUM, fcm_message

from .test_api import BaseAPITest


class PushTokenTest(BaseAPITest):
    def test_token_registered_once_per_phone(self):
        r = self.client_for(self.hse).post("/api/auth/push-token/", {"token": "tok-hp-1"}, format="json")
        self.assertEqual(r.status_code, 200)
        # HP yang sama dipakai login akun lain -> token pindah, akun lama tidak lagi menerima
        self.client_for(self.pengawas).post("/api/auth/push-token/", {"token": "tok-hp-1"}, format="json")
        self.hse.refresh_from_db(); self.pengawas.refresh_from_db()
        self.assertEqual(self.hse.fcm_token, "")
        self.assertEqual(self.pengawas.fcm_token, "tok-hp-1")
        self.assertEqual(self.client_for(self.pengawas).delete("/api/auth/push-token/").status_code, 204)
        self.pengawas.refresh_from_db()
        self.assertEqual(self.pengawas.fcm_token, "")
        self.assertEqual(self.client_for(self.hse).post("/api/auth/push-token/", {}, format="json").status_code, 400)

    def test_test_push_explains_missing_setup(self):
        r = self.client_for(self.hse).post("/api/auth/push-token/tes/", {"darurat": True}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("fcm_token", r.data["detail"])


class FcmMessageTest(BaseAPITest):
    def test_sos_uses_alarm_channel(self):
        m = fcm_message("tok", "SOS - Kebakaran", "Gudang", "DARURAT", {"tipe": "sosalert", "id": "abc"})["message"]
        self.assertEqual(m["android"]["priority"], "HIGH")
        self.assertEqual(m["android"]["notification"]["channel_id"], KANAL_SOS)
        self.assertEqual(m["android"]["notification"]["notification_priority"], "PRIORITY_MAX")
        self.assertEqual(m["data"]["tipe"], "sosalert")
        normal = fcm_message("tok", "APD", "x", "NORMAL")["message"]
        self.assertEqual(normal["android"]["notification"]["channel_id"], KANAL_UMUM)

    @override_settings(NOTIF_CHANNELS=["PUSH"], FCM_CREDENTIALS_FILE="dummy.json")
    def test_sos_pushes_to_every_responder_phone_but_not_reporter(self):
        for u, t in [(self.hse, "t-hse"), (self.pengawas, "t-pgw"), (self.manajer, "t-mgr"), (self.pekerja, "t-pkj")]:
            u.fcm_token = t
            u.save()
        sent = []

        class Resp:
            status_code, text = 200, "{}"

            def raise_for_status(self):
                pass

        def fake_post(url, headers, json, timeout):
            sent.append(json["message"]["token"])
            return Resp()

        with mock.patch("apps.notifications.providers._fcm_auth", return_value=("akses", "proyek")), \
             mock.patch("apps.notifications.providers.requests.post", side_effect=fake_post):
            self.client_for(self.pekerja).post("/api/sos/", {"jenis": "KEBAKARAN", "lokasi": "Gudang"}, format="json")
        self.assertEqual(sorted(sent), ["t-hse", "t-mgr", "t-pgw"])

    @override_settings(NOTIF_CHANNELS=["PUSH"], FCM_CREDENTIALS_FILE="dummy.json")
    def test_unregistered_token_is_cleared(self):
        self.hse.fcm_token = "kadaluarsa"
        self.hse.save()

        class Resp:
            status_code, text = 404, '{"error": {"details": [{"errorCode": "UNREGISTERED"}]}}'

            def raise_for_status(self):
                raise AssertionError("tidak boleh dipanggil")

        with mock.patch("apps.notifications.providers._fcm_auth", return_value=("akses", "proyek")), \
             mock.patch("apps.notifications.providers.requests.post", return_value=Resp()):
            self.client_for(self.pekerja).post("/api/sos/", {"jenis": "MEDIS"}, format="json")
        self.hse.refresh_from_db()
        self.assertEqual(self.hse.fcm_token, "")
        self.assertTrue(Notification.objects.filter(penerima=self.hse, kanal="PUSH", status="DILEWATI").exists())


@override_settings(SOS_ESKALASI_MENIT=2, SOS_ESKALASI_MAKS=3)
class EskalasiTest(BaseAPITest):
    def test_unhandled_sos_is_rebroadcast_until_handled(self):
        sid = self.client_for(self.pekerja).post("/api/sos/", {"jenis": "KECELAKAAN"}, format="json").data["id"]
        alert = SOSAlert.objects.get(pk=sid)
        self.assertEqual(alert.jumlah_siaran, 1)

        call_command("eskalasi_sos", stdout=StringIO())  # baru saja dikirim: belum diulang
        alert.refresh_from_db()
        self.assertEqual(alert.jumlah_siaran, 1)

        SOSAlert.objects.filter(pk=sid).update(terakhir_disiarkan=timezone.now() - timedelta(minutes=3),
                                               created_at=timezone.now() - timedelta(minutes=3))
        call_command("eskalasi_sos", stdout=StringIO())
        alert.refresh_from_db()
        self.assertEqual(alert.jumlah_siaran, 2)
        self.assertTrue(Notification.objects.filter(penerima=self.hse, judul__startswith="SOS BELUM DITANGANI").exists())

        # setelah ditangani: berhenti, dan tim lain dikabari
        self.client_for(self.pengawas).post(f"/api/sos/{sid}/tangani/")
        self.assertTrue(Notification.objects.filter(penerima=self.hse, judul__startswith="SOS ditangani").exists())
        self.assertFalse(Notification.objects.filter(penerima=self.pengawas, judul__startswith="SOS ditangani").exists())
        SOSAlert.objects.filter(pk=sid).update(terakhir_disiarkan=timezone.now() - timedelta(minutes=10))
        call_command("eskalasi_sos", stdout=StringIO())
        alert.refresh_from_db()
        self.assertEqual(alert.jumlah_siaran, 2)

    def test_stops_at_maximum(self):
        sid = self.client_for(self.pekerja).post("/api/sos/", {"jenis": "GAS"}, format="json").data["id"]
        for _ in range(5):
            SOSAlert.objects.filter(pk=sid).update(terakhir_disiarkan=timezone.now() - timedelta(minutes=5))
            call_command("eskalasi_sos", stdout=StringIO())
        self.assertEqual(SOSAlert.objects.get(pk=sid).jumlah_siaran, 3)
