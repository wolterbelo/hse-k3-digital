"""
Test otomatis alur utama aplikasi.
Jalankan:  python manage.py test tests
"""
import uuid
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.capa.models import CorrectiveAction
from apps.emergency.models import SOSAlert
from apps.incidents.models import Incident
from apps.iot.models import Device
from apps.notifications.models import Notification


def make_user(username, role):
    u = User.objects.create_user(username=username, password="rahasia123", role=role, first_name=username.title())
    return u


class BaseAPITest(TestCase):
    def setUp(self):
        import tempfile
        from django.test import override_settings
        self._media_dasar = override_settings(MEDIA_ROOT=tempfile.mkdtemp())
        self._media_dasar.enable()
        self.addCleanup(self._media_dasar.disable)
        self.pekerja = make_user("joko", "PEKERJA")
        self.pekerja2 = make_user("dedi", "PEKERJA")
        self.pengawas = make_user("budi", "PENGAWAS")
        self.hse = make_user("rina", "HSE_OFFICER")
        self.manajer = make_user("agus", "MANAJEMEN")

    def bukti(self, nama="scan-bertanda-tangan.pdf", isi=b"%PDF-1.4 bukti"):
        from django.core.files.uploadedfile import SimpleUploadedFile
        return SimpleUploadedFile(nama, isi, content_type="application/pdf")

    def client_for(self, user):
        c = APIClient()
        c.force_authenticate(user)
        return c

    def incident_payload(self, **kw):
        data = {
            "kategori": "UNSAFE_CONDITION", "tingkat_keparahan": "SEDANG", "judul": "Kabel terkelupas",
            "deskripsi": "Dekat panel 3", "lokasi": "Area CNC", "latitude": "-6.2850000",
            "longitude": "107.1700000", "waktu_kejadian": timezone.now().isoformat(),
        }
        data.update(kw)
        return data


class AuthTest(BaseAPITest):
    def test_login_returns_token_and_profile(self):
        r = APIClient().post("/api/auth/login/", {"username": "joko", "password": "rahasia123"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)
        self.assertEqual(r.data["user"]["role"], "PEKERJA")

    def test_unauthenticated_blocked(self):
        self.assertEqual(APIClient().get("/api/incidents/").status_code, 401)


class IncidentTest(BaseAPITest):
    def test_report_numbering_notification_and_scope(self):
        c = self.client_for(self.pekerja)
        r = c.post("/api/incidents/", self.incident_payload(), format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertTrue(r.data["nomor"].startswith("INS-"))
        self.assertEqual(r.data["status"], "DILAPORKAN")
        # HSE & pengawas mendapat notifikasi in-app
        self.assertTrue(Notification.objects.filter(penerima=self.hse, kanal="IN_APP").exists())
        # pekerja lain tidak bisa melihat laporan ini
        self.assertEqual(self.client_for(self.pekerja2).get("/api/incidents/").data["count"], 0)
        self.assertEqual(self.client_for(self.manajer).get("/api/incidents/").data["count"], 1)

    def test_only_hse_can_verify(self):
        r = self.client_for(self.pekerja).post("/api/incidents/", self.incident_payload(), format="json")
        iid = r.data["id"]
        bad = self.client_for(self.pekerja).post(f"/api/incidents/{iid}/verifikasi/", {"status": "SELESAI"})
        self.assertEqual(bad.status_code, 403)
        ok = self.client_for(self.hse).post(f"/api/incidents/{iid}/verifikasi/",
                                            {"status": "DIVERIFIKASI", "catatan": "Valid"}, format="json")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.data["status"], "DIVERIFIKASI")
        self.assertEqual(len(ok.data["log"]), 2)  # dibuat + diverifikasi (jejak audit)
        # setelah diverifikasi, pelapor tidak bisa mengubah lagi
        edit = self.client_for(self.pekerja).patch(f"/api/incidents/{iid}/", {"judul": "x"}, format="json")
        self.assertEqual(edit.status_code, 403)

    def test_close_requires_evidence(self):
        iid = self.client_for(self.pekerja).post("/api/incidents/", self.incident_payload(), format="json").data["id"]
        hse = self.client_for(self.hse)
        r = hse.post(f"/api/incidents/{iid}/verifikasi/", {"status": "SELESAI"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(hse.get(f"/api/incidents/{iid}/").data["status"], "DILAPORKAN")
        # menolak laporan tidak valid tidak perlu bukti
        r = hse.post(f"/api/incidents/{iid}/verifikasi/", {"status": "INVESTIGASI"}, format="json")
        self.assertEqual(r.status_code, 200)
        r = hse.post(f"/api/incidents/{iid}/verifikasi/",
                     {"status": "SELESAI", "catatan": "Ditutup", "bukti": self.bukti()}, format="multipart")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data["status"], "SELESAI")
        self.assertTrue(r.data["bukti_penutupan"])


class PTWTest(BaseAPITest):
    def payload(self):
        mulai = timezone.now()
        return {"jenis_pekerjaan": "PANAS", "judul": "Las rangka", "lokasi": "Workshop",
                "mulai": mulai.isoformat(), "selesai": (mulai + timedelta(hours=4)).isoformat(),
                "apd": ["Helm", "Kedok las"]}

    def test_two_stage_approval(self):
        r = self.client_for(self.pekerja).post("/api/ptw/", self.payload(), format="json")
        self.assertEqual(r.status_code, 201, r.data)
        pid = r.data["id"]
        # HSE belum boleh approve sebelum pengawas
        self.assertEqual(self.client_for(self.hse).post(f"/api/ptw/{pid}/setujui/").status_code, 403)
        r1 = self.client_for(self.pengawas).post(f"/api/ptw/{pid}/setujui/", {"catatan": "OK"}, format="json")
        self.assertEqual(r1.data["status"], "DISETUJUI_PENGAWAS")
        r2 = self.client_for(self.hse).post(f"/api/ptw/{pid}/setujui/")
        self.assertEqual(r2.data["status"], "AKTIF")
        self.assertEqual(len(r2.data["approvals"]), 2)
        # tanpa scan PTW bertanda tangan -> ditolak, status tetap AKTIF
        tanpa = self.client_for(self.pekerja).post(f"/api/ptw/{pid}/tutup/", {"catatan": "selesai"}, format="json")
        self.assertEqual(tanpa.status_code, 400)
        self.assertIn("bukti", tanpa.data)
        self.assertEqual(self.client_for(self.pekerja).get(f"/api/ptw/{pid}/").data["status"], "AKTIF")
        # file selain PDF/foto ditolak
        exe = self.client_for(self.pekerja).post(f"/api/ptw/{pid}/tutup/", {"bukti": self.bukti("virus.exe")},
                                                 format="multipart")
        self.assertEqual(exe.status_code, 400)
        r3 = self.client_for(self.pekerja).post(f"/api/ptw/{pid}/tutup/",
                                                {"catatan": "selesai", "bukti": self.bukti()}, format="multipart")
        self.assertEqual(r3.data["status"], "SELESAI")
        self.assertTrue(r3.data["bukti_penutupan"])

    def test_reject_and_time_validation(self):
        bad = self.payload()
        bad["selesai"] = bad["mulai"]
        self.assertEqual(self.client_for(self.pekerja).post("/api/ptw/", bad, format="json").status_code, 400)
        pid = self.client_for(self.pekerja).post("/api/ptw/", self.payload(), format="json").data["id"]
        r = self.client_for(self.pengawas).post(f"/api/ptw/{pid}/tolak/", {"catatan": "APD kurang"}, format="json")
        self.assertEqual(r.data["status"], "DITOLAK")


class InspectionCapaTest(BaseAPITest):
    def test_score_and_auto_capa_then_lifecycle(self):
        checklist = [
            {"item": "APAR tersedia", "hasil": "SESUAI"},
            {"item": "Tekanan hijau", "hasil": "TIDAK_SESUAI", "catatan": "APAR kosong"},
            {"item": "Label", "hasil": "SESUAI"},
            {"item": "Tidak relevan", "hasil": "NA"},
        ]
        # pekerja tidak boleh membuat inspeksi
        p = {"tipe": "APAR", "lokasi": "Gudang", "tanggal": timezone.now().isoformat(), "checklist_json": checklist}
        self.assertEqual(self.client_for(self.pekerja).post("/api/inspections/", p, format="json").status_code, 403)
        r = self.client_for(self.pengawas).post("/api/inspections/", p, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(float(r.data["skor"]), 66.7)
        self.assertEqual(r.data["jumlah_temuan"], 1)
        capa = CorrectiveAction.objects.get(inspection_id=r.data["id"])
        self.assertEqual(capa.sumber_tipe, "INSPEKSI")

        c = self.client_for(self.pengawas)  # PIC = inspektur
        self.assertEqual(c.post(f"/api/capa/{capa.id}/mulai/").data["status"], "PROSES")
        self.assertEqual(c.post(f"/api/capa/{capa.id}/selesai/", {"catatan": "Diisi ulang"}).status_code, 400)
        self.assertEqual(c.get(f"/api/capa/{capa.id}/").data["status"], "PROSES")
        r = c.post(f"/api/capa/{capa.id}/selesai/", {"catatan": "Diisi ulang", "bukti": self.bukti("foto.jpg")},
                   format="multipart")
        self.assertEqual(r.data["status"], "SELESAI", r.data)
        v = self.client_for(self.hse).post(f"/api/capa/{capa.id}/verifikasi/", {"diterima": True}, format="json")
        self.assertEqual(v.data["status"], "TERVERIFIKASI")

    def test_invalid_checklist_rejected(self):
        p = {"tipe": "APD", "lokasi": "A", "tanggal": timezone.now().isoformat(),
             "checklist_json": [{"item": "Helm", "hasil": "MUNGKIN"}]}
        self.assertEqual(self.client_for(self.hse).post("/api/inspections/", p, format="json").status_code, 400)


class SOSTest(BaseAPITest):
    def test_sos_broadcast_and_handle(self):
        r = self.client_for(self.pekerja).post("/api/sos/", {"jenis": "KECELAKAAN", "pesan": "Ada yang jatuh",
                                                             "latitude": "-6.28", "longitude": "107.17"}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        for u in (self.hse, self.pengawas, self.manajer):
            self.assertTrue(Notification.objects.filter(penerima=u, prioritas="DARURAT").exists())
        aktif = self.client_for(self.hse).get("/api/sos/aktif/")
        self.assertEqual(len(aktif.data), 1)
        h = self.client_for(self.hse).post(f"/api/sos/{r.data['id']}/tangani/")
        self.assertEqual(h.data["status"], "DITANGANI")
        self.assertIsNotNone(h.data["waktu_respon_detik"])


class IoTTest(BaseAPITest):
    def test_ingest_alarm_creates_single_sos(self):
        dev = Device.objects.create(device_id="GAS-01", nama="Gas IPAL", lokasi="IPAL")
        c = APIClient()
        body = {"device_id": "GAS-01", "readings": [{"parameter": "H2S", "nilai": 15}, {"parameter": "O2", "nilai": 20.9}]}
        self.assertEqual(c.post("/api/iot/ingest/", body, format="json", HTTP_X_DEVICE_KEY="salah").status_code, 401)
        r = c.post("/api/iot/ingest/", body, format="json", HTTP_X_DEVICE_KEY=dev.api_key)
        self.assertEqual(r.status_code, 201)
        self.assertEqual([h["status"] for h in r.data["hasil"]], ["ALARM", "NORMAL"])
        self.assertIsNotNone(r.data["sos_id"])
        # kirim lagi -> tidak membuat SOS dobel (jeda 10 menit)
        c.post("/api/iot/ingest/", body, format="json", HTTP_X_DEVICE_KEY=dev.api_key)
        self.assertEqual(SOSAlert.objects.filter(sumber="IOT").count(), 1)


class SyncTest(BaseAPITest):
    def test_push_is_idempotent_and_pull_returns_updates(self):
        c = self.client_for(self.pekerja)
        iid = str(uuid.uuid4())
        body = {"incidents": [self.incident_payload(id=iid)], "sos": []}
        r1 = c.post("/api/sync/push/", body, format="json")
        self.assertEqual(r1.data["incidents"][0]["status"], "created", r1.data)
        r2 = c.post("/api/sync/push/", body, format="json")  # dikirim ulang karena sinyal putus
        self.assertEqual(r2.data["incidents"][0]["status"], "exists")
        self.assertEqual(Incident.objects.filter(pk=iid).count(), 1)

        since = r1.data["server_time"]
        self.client_for(self.hse).post(f"/api/incidents/{iid}/verifikasi/", {"status": "DIVERIFIKASI"}, format="json")
        pull = c.get("/api/sync/pull/", {"since": since})
        self.assertEqual(pull.status_code, 200)
        self.assertEqual(pull.data["incidents"][0]["status"], "DIVERIFIKASI")

    def test_pekerja_cannot_push_inspection(self):
        body = {"inspections": [{"id": str(uuid.uuid4()), "tipe": "APD", "lokasi": "A",
                                 "tanggal": timezone.now().isoformat(),
                                 "checklist_json": [{"item": "Helm", "hasil": "SESUAI"}]}]}
        r = self.client_for(self.pekerja).post("/api/sync/push/", body, format="json")
        self.assertEqual(r.data["inspections"][0]["status"], "error")


class DashboardTest(BaseAPITest):
    def test_summary_permissions_and_rates(self):
        from apps.dashboard.models import ManHours
        today = timezone.localdate()
        ManHours.objects.create(periode=today.replace(day=1), total_jam=100_000)
        Incident.objects.create(pelapor=self.pekerja, kategori="LTI", judul="x", deskripsi="x",
                                waktu_kejadian=timezone.now(), hari_hilang=3)
        self.assertEqual(self.client_for(self.pekerja).get("/api/dashboard/summary/").status_code, 403)
        r = self.client_for(self.manajer).get("/api/dashboard/summary/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["kpi"]["lti"], 1)
        self.assertEqual(r.data["kpi"]["ltifr"], 10.0)        # 1 x 1jt / 100rb
        self.assertEqual(r.data["kpi"]["severity_rate"], 30.0)  # 3 x 1jt / 100rb
        self.assertEqual(r.data["kpi"]["hari_tanpa_lti"], 0)
