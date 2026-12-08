"""
Test modul tambahan: HIRADC/JSA, pelatihan, toolbox, MCU, lingkungan kerja, limbah B3, APD, drill,
P2K3, dokumen SMK3, laporan semester, ringkasan kepatuhan, pengingat.
    python manage.py test tests
"""
import uuid
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.utils import timezone

from apps.accounts.models import Sertifikasi
from apps.capa.models import CorrectiveAction
from apps.environment.models import WasteType
from apps.notifications.models import Notification

from .test_api import BaseAPITest


class HiradcTest(BaseAPITest):
    def payload(self):
        return {
            "judul": "HIRADC CNC", "tanggal": str(timezone.localdate()),
            "items": [
                {"kegiatan": "Operasi CNC", "bahaya": "Mesin berputar", "risiko": "Terjepit",
                 "peluang": 4, "keparahan": 5, "peluang_sisa": 1, "keparahan_sisa": 5},
                {"kegiatan": "Housekeeping", "bahaya": "Lantai licin", "risiko": "Terpeleset",
                 "peluang": 2, "keparahan": 2},
            ],
        }

    def test_risk_score_level_and_approval_flow(self):
        r = self.client_for(self.pengawas).post("/api/hiradc/", self.payload(), format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["items"][0]["skor"], 20)
        self.assertEqual(r.data["items"][0]["tingkat"], "EKSTREM")
        self.assertEqual(r.data["items"][0]["tingkat_sisa"], "SEDANG")
        self.assertEqual(r.data["items"][1]["tingkat"], "RENDAH")
        self.assertEqual(r.data["ringkasan"]["EKSTREM"], 1)
        hid = r.data["id"]

        # pengawas tidak boleh menyetujui, HSE boleh
        self.assertEqual(self.client_for(self.pengawas).post(f"/api/hiradc/{hid}/setujui/").status_code, 403)
        self.assertEqual(self.client_for(self.hse).post(f"/api/hiradc/{hid}/setujui/").status_code, 400)
        r = self.client_for(self.hse).post(f"/api/hiradc/{hid}/setujui/", {"bukti": self.bukti()}, format="multipart")
        self.assertEqual(r.data["status"], "DISETUJUI")
        self.assertTrue(r.data["bukti_persetujuan"])

        # diubah setelah disetujui -> kembali draft
        r = self.client_for(self.hse).patch(f"/api/hiradc/{hid}/", {"judul": "HIRADC CNC rev 1"}, format="json")
        self.assertEqual(r.data["status"], "DRAFT")
        self.assertIsNone(r.data["bukti_persetujuan"])  # scan lama tidak berlaku untuk isi baru

    def test_validation_and_worker_cannot_write(self):
        p = self.payload()
        p["items"][0]["peluang"] = 9
        self.assertEqual(self.client_for(self.hse).post("/api/hiradc/", p, format="json").status_code, 400)
        self.assertEqual(self.client_for(self.pekerja).post("/api/hiradc/", self.payload(), format="json")
                         .status_code, 403)

    def test_jsa_requires_steps(self):
        c = self.client_for(self.pengawas)
        r = c.post("/api/jsa/", {"pekerjaan": "Ganti belt", "tanggal": str(timezone.localdate()), "langkah": []},
                   format="json")
        self.assertEqual(r.status_code, 400)
        r = c.post("/api/jsa/", {"pekerjaan": "Ganti belt", "tanggal": str(timezone.localdate()),
                                 "langkah": [{"langkah": "LOTO", "bahaya": "Mesin hidup", "pengendalian": "Gembok"}]},
                   format="json")
        self.assertEqual(r.status_code, 201)
        self.assertTrue(r.data["nomor"].startswith("JSA-"))


class JsaAksesTest(BaseAPITest):
    """JSA boleh dibuat semua pemilik akun; pembuat mengelola drafnya; HSE menyetujui."""

    def jsa(self, **kw):
        d = {"pekerjaan": "Ganti belt conveyor", "lokasi": "Line 2", "tanggal": str(timezone.localdate()),
             "langkah": [{"langkah": "LOTO", "bahaya": "Mesin hidup", "pengendalian": "Gembok", "pic": "Koordinator"}]}
        d.update(kw)
        return d

    def test_koordinator_pekerja_can_create_and_hse_notified(self):
        r = self.client_for(self.pekerja).post("/api/jsa/", self.jsa(), format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["status"], "DRAFT")
        self.assertEqual(str(r.data["dibuat_oleh"]), str(self.pekerja.id))
        self.assertTrue(r.data["bisa_ubah"])
        self.assertTrue(Notification.objects.filter(penerima=self.hse, judul__startswith="JSA baru").exists())

    def test_owner_edits_own_draft_others_cannot(self):
        r = self.client_for(self.pekerja).post("/api/jsa/", self.jsa(), format="json")
        url = f"/api/jsa/{r.data['id']}/"
        self.assertEqual(self.client_for(self.pekerja).patch(url, {"lokasi": "Line 3"}, format="json").status_code, 200)
        lain = self.client_for(self.pekerja2)
        self.assertFalse(lain.get(url).data["bisa_ubah"])
        self.assertEqual(lain.patch(url, {"lokasi": "X"}, format="json").status_code, 403)
        self.assertEqual(lain.delete(url).status_code, 403)
        self.assertEqual(self.client_for(self.pengawas).patch(url, {"lokasi": "Line 4"}, format="json").status_code, 200)

    def test_only_hse_officer_approves_and_approved_locked_for_owner(self):
        r = self.client_for(self.pekerja).post("/api/jsa/", self.jsa(), format="json")
        url = f"/api/jsa/{r.data['id']}/"
        self.assertEqual(self.client_for(self.pekerja).post(url + "setujui/").status_code, 403)
        self.assertEqual(self.client_for(self.pengawas).post(url + "setujui/").status_code, 403)
        self.assertEqual(self.client_for(self.hse).post(url + "setujui/").status_code, 400)
        self.assertEqual(self.client_for(self.hse).post(url + "setujui/", {"bukti": self.bukti()},
                                                        format="multipart").data["status"], "DISETUJUI")
        pembuat = self.client_for(self.pekerja)
        self.assertFalse(pembuat.get(url).data["bisa_ubah"])
        self.assertEqual(pembuat.patch(url, {"lokasi": "Y"}, format="json").status_code, 403)
        self.assertEqual(pembuat.delete(url).status_code, 403)
        # HSE boleh merevisi; status kembali DRAFT
        self.assertEqual(self.client_for(self.hse).patch(url, {"lokasi": "Z"}, format="json").data["status"], "DRAFT")

    def test_owner_can_delete_own_draft(self):
        r = self.client_for(self.pekerja).post("/api/jsa/", self.jsa(), format="json")
        self.assertEqual(self.client_for(self.pekerja).delete(f"/api/jsa/{r.data['id']}/").status_code, 204)

class JsaSyncTest(BaseAPITest):
    """JSA dari HP: dibuat offline lewat /sync/push/, ditarik lewat /sync/pull/."""

    def item(self, **kw):
        d = {"id": str(uuid.uuid4()), "pekerjaan": "Las pipa", "lokasi": "Workshop", "tanggal": str(timezone.localdate()),
             "apd": ["Helm", "Kedok las"], "langkah": [{"langkah": "Siapkan APAR", "bahaya": "Api", "pengendalian": "Fire watch"}]}
        d.update(kw)
        return d

    def test_push_is_idempotent_and_notifies_hse(self):
        item = self.item()
        c = self.client_for(self.pekerja)
        r = c.post("/api/sync/push/", {"jsa": [item]}, format="json")
        self.assertEqual(r.data["jsa"][0]["status"], "created", r.data)
        self.assertTrue(r.data["jsa"][0]["nomor"].startswith("JSA-"))
        self.assertEqual(c.post("/api/sync/push/", {"jsa": [item]}, format="json").data["jsa"][0]["status"], "exists")
        self.assertEqual(Notification.objects.filter(penerima=self.hse, judul__startswith="JSA baru").count(), 1)
        bad = self.item(langkah=[])
        self.assertEqual(c.post("/api/sync/push/", {"jsa": [bad]}, format="json").data["jsa"][0]["status"], "error")

    def test_pull_scope_own_and_approved_only(self):
        milik_saya = self.item()
        draf_orang_lain = self.item(pekerjaan="Draf orang lain")
        disetujui = self.item(pekerjaan="Sudah disetujui")
        self.client_for(self.pekerja).post("/api/sync/push/", {"jsa": [milik_saya]}, format="json")
        self.client_for(self.pekerja2).post("/api/sync/push/", {"jsa": [draf_orang_lain, disetujui]}, format="json")
        self.client_for(self.hse).post(f"/api/jsa/{disetujui['id']}/setujui/", {"bukti": self.bukti()}, format="multipart")
        ids = {j["id"] for j in self.client_for(self.pekerja).get("/api/sync/pull/").data["jsa"]}
        self.assertEqual(ids, {milik_saya["id"], disetujui["id"]})
        semua = {j["id"] for j in self.client_for(self.manajer).get("/api/sync/pull/").data["jsa"]}
        self.assertEqual(len(semua), 3)
        mine = [j for j in self.client_for(self.pekerja).get("/api/sync/pull/").data["jsa"] if j["id"] == milik_saya["id"]][0]
        self.assertTrue(mine["bisa_ubah"])

class TrainingToolboxTest(BaseAPITest):
    def test_training_participants_replace_and_scope(self):
        c = self.client_for(self.hse)
        r = c.post("/api/pelatihan/", {
            "jenis": "SAFETY_INDUCTION", "judul": "Induction", "tanggal": str(timezone.localdate()), "durasi_jam": 2,
            "peserta": [{"user": str(self.pekerja.id), "nilai_post": 80},
                        {"nama": "Tamu kontraktor", "perusahaan": "CV A", "nilai_post": 60}],
        }, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["jumlah_peserta"], 2)
        self.assertEqual(r.data["jam_orang"], 4.0)
        lulus = {p["nama_tampil"]: p["lulus"] for p in r.data["peserta"]}
        self.assertTrue(lulus["Joko"])
        self.assertFalse(lulus["Tamu kontraktor"])

        tid = r.data["id"]
        r = c.patch(f"/api/pelatihan/{tid}/", {"peserta": [{"user": str(self.pekerja2.id)}]}, format="json")
        self.assertEqual(len(r.data["peserta"]), 1)

        # pekerja hanya melihat pelatihan yang ia ikuti
        self.assertEqual(self.client_for(self.pekerja).get("/api/pelatihan/").data["count"], 0)
        self.assertEqual(self.client_for(self.pekerja2).get("/api/pelatihan/").data["count"], 1)

    def test_participant_needs_user_or_name(self):
        r = self.client_for(self.hse).post("/api/pelatihan/", {
            "jenis": "PELATIHAN_K3", "judul": "APAR", "tanggal": str(timezone.localdate()), "peserta": [{}]},
            format="json")
        self.assertEqual(r.status_code, 400)

    def test_toolbox_self_attendance(self):
        r = self.client_for(self.pengawas).post("/api/toolbox/", {
            "waktu": timezone.now().isoformat(), "lokasi": "Area CNC", "topik": "LOTO"}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["pemimpin"], self.pengawas.id)
        mid = r.data["id"]

        self.assertEqual(self.client_for(self.pekerja).post("/api/toolbox/", {
            "waktu": timezone.now().isoformat(), "lokasi": "x", "topik": "y"}, format="json").status_code, 403)

        c = self.client_for(self.pekerja)
        self.assertEqual(len(c.get("/api/toolbox/hari-ini/").data), 1)
        r = c.post(f"/api/toolbox/{mid}/hadir/")
        self.assertTrue(r.data["saya_hadir"])
        r = c.post(f"/api/toolbox/{mid}/hadir/")  # dua kali tetap satu
        self.assertEqual(r.data["jumlah_peserta"], 1)
        self.assertEqual(r.data["peserta"][0]["cara"], "HP")


class HealthTest(BaseAPITest):
    def test_mcu_is_confidential(self):
        hse = self.client_for(self.hse)
        r = hse.post("/api/mcu/", {"pekerja": str(self.pekerja.id), "jenis": "BERKALA",
                                   "tanggal": str(timezone.localdate()), "kelaikan": "FIT_CATATAN",
                                   "rekomendasi": "Tidak bekerja di ketinggian",
                                   "berlaku_sampai": str(timezone.localdate() + timedelta(days=10))}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["status_jadwal"], "SEGERA")

        self.assertEqual(self.client_for(self.pekerja).get("/api/mcu/").data["count"], 1)
        self.assertEqual(self.client_for(self.pekerja2).get("/api/mcu/").data["count"], 0)
        self.assertEqual(self.client_for(self.pengawas).get("/api/mcu/").data["count"], 0)
        self.assertEqual(self.client_for(self.manajer).get("/api/mcu/").data["count"], 0)
        self.assertEqual(self.client_for(self.pengawas).post("/api/mcu/", {}, format="json").status_code, 403)

    def test_work_env_compliance_direction(self):
        c = self.client_for(self.hse)
        base = {"tanggal": str(timezone.localdate()), "lokasi": "Kompresor", "faktor": "FISIKA", "satuan": "dBA"}
        r = c.post("/api/lingkungan-kerja/", {**base, "parameter": "Bising", "nilai": 91, "nab": 85}, format="json")
        self.assertFalse(r.data["memenuhi"])
        r = c.post("/api/lingkungan-kerja/", {**base, "faktor": "PENCAHAYAAN", "parameter": "Lux", "satuan": "lux",
                                              "nilai": 320, "nab": 300, "arah": "MIN"}, format="json")
        self.assertTrue(r.data["memenuhi"])


class WasteTest(BaseAPITest):
    def test_balance_fifo_and_storage_limit(self):
        jt = WasteType.objects.create(kode="B999x", nama="Uji", satuan="kg", masa_simpan_hari=90)
        c = self.client_for(self.hse)
        today = timezone.localdate()
        for d, j in [(100, 50), (40, 30)]:
            r = c.post("/api/limbah/log/", {"jenis": str(jt.id), "arah": "MASUK",
                                            "tanggal": str(today - timedelta(days=d)), "jumlah": j}, format="json")
            self.assertEqual(r.status_code, 201, r.data)
        # keluar wajib menyebut pengangkut
        r = c.post("/api/limbah/log/", {"jenis": str(jt.id), "arah": "KELUAR", "tanggal": str(today),
                                        "jumlah": 20}, format="json")
        self.assertEqual(r.status_code, 400)

        n = {x["kode"]: x for x in c.get("/api/limbah/log/neraca/").data}["B999x"]
        self.assertEqual(n["sisa"], 80)
        self.assertEqual(n["status"], "MELEWATI")  # masuk 100 hari lalu, batas 90 hari

        c.post("/api/limbah/log/", {"jenis": str(jt.id), "arah": "KELUAR", "tanggal": str(today), "jumlah": 50,
                                    "tujuan": "PT Pengangkut Berizin", "no_manifest": "FES-1"}, format="json")
        n = {x["kode"]: x for x in c.get("/api/limbah/log/neraca/").data}["B999x"]
        self.assertEqual(n["sisa"], 30)
        self.assertEqual(n["status"], "AMAN")  # sisa berasal dari batch 40 hari lalu


class ApdDrillTest(BaseAPITest):
    def test_apd_handover_and_receipt(self):
        r = self.client_for(self.pengawas).post("/api/apd/", {
            "penerima": str(self.pekerja.id), "kategori": "KAKI", "nama_item": "Safety shoes",
            "tanggal_serah": str(timezone.localdate() - timedelta(days=400)), "umur_pakai_bulan": 12}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["status_ganti"], "JATUH_TEMPO")
        self.assertTrue(Notification.objects.filter(penerima=self.pekerja, judul__icontains="APD").exists())
        aid = r.data["id"]
        self.assertEqual(self.client_for(self.hse).post(f"/api/apd/{aid}/terima/").status_code, 403)
        r = self.client_for(self.pekerja).post(f"/api/apd/{aid}/terima/")
        self.assertIsNotNone(r.data["diterima_pada"])
        self.assertEqual(self.client_for(self.pekerja2).get("/api/apd/").data["count"], 0)

    def test_drill_duration(self):
        r = self.client_for(self.hse).post("/api/drill/", {
            "jenis": "KEBAKARAN", "tanggal": str(timezone.localdate()), "lokasi": "Pabrik", "skenario": "Gudang",
            "jam_alarm": "10:00:00", "jam_berkumpul": "10:06:30", "jumlah_peserta": 40}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["durasi_evakuasi_menit"], 6.5)


class ComplianceTest(BaseAPITest):
    def test_p2k3_decisions_become_capa_once(self):
        c = self.client_for(self.hse)
        r = c.post("/api/p2k3/", {
            "tanggal": timezone.now().isoformat(), "tempat": "Ruang rapat", "pimpinan_rapat": "Agus",
            "agenda": "Evaluasi", "keputusan": [
                {"uraian": "Ganti hand pallet", "pic": str(self.pengawas.id),
                 "tenggat": str(timezone.localdate() + timedelta(days=7))},
                {"uraian": "Catatan tanpa PIC"},
            ]}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        rid = r.data["id"]
        r = c.post(f"/api/p2k3/{rid}/buat-capa/")
        self.assertEqual(r.data["dibuat"], 1)
        self.assertTrue(r.data["rapat"]["keputusan"][0]["capa_nomor"].startswith("CAPA-"))
        r = c.post(f"/api/p2k3/{rid}/buat-capa/")
        self.assertEqual(r.data["dibuat"], 0)
        self.assertEqual(CorrectiveAction.objects.filter(pic=self.pengawas).count(), 1)
        # pekerja tidak melihat notulen
        self.assertEqual(self.client_for(self.pekerja).get("/api/p2k3/").data["count"], 0)

    def test_semester_report_readiness_and_dashboard(self):
        c = self.client_for(self.hse)
        c.post("/api/dokumen-smk3/", {"kode": "KEB-01", "judul": "Kebijakan K3", "jenis": "KEBIJAKAN", "elemen": 1,
                                      "tanggal_berlaku": str(timezone.localdate()),
                                      "tanggal_tinjau": str(timezone.localdate() + timedelta(days=5)),
                                      "file": self.bukti("kebijakan.pdf")}, format="multipart")
        k = {x["elemen"]: x for x in c.get("/api/dokumen-smk3/kesiapan/").data}
        self.assertEqual(len(k), 12)
        self.assertEqual(k[1]["perlu_tinjau"], 1)

        today = timezone.localdate()
        r = c.get("/api/p2k3/laporan/", {"tahun": today.year, "semester": 1 if today.month <= 6 else 2})
        self.assertEqual(r.status_code, 200)
        for key in ("perusahaan", "data_k3", "kegiatan", "periode"):
            self.assertIn(key, r.data)
        self.assertTrue(r.data["kegiatan"]["kebijakan_k3"])
        self.assertEqual(self.client_for(self.pekerja).get("/api/p2k3/laporan/").status_code, 403)

        Sertifikasi.objects.create(user=self.pekerja, nama="SIO Forklift", berlaku_sampai=today - timedelta(days=1))
        d = self.client_for(self.manajer).get("/api/dashboard/kepatuhan/").data
        self.assertEqual(d["sertifikat_kadaluarsa"], 1)
        self.assertEqual(d["dokumen_perlu_tinjau"], 1)
        self.assertEqual(self.client_for(self.pekerja).get("/api/dashboard/kepatuhan/").status_code, 403)

    def test_company_profile_permissions(self):
        self.assertEqual(self.client_for(self.pekerja).get("/api/profil-perusahaan/").status_code, 200)
        self.assertEqual(self.client_for(self.pekerja).put("/api/profil-perusahaan/", {"nama": "X"},
                                                           format="json").status_code, 403)
        r = self.client_for(self.hse).put("/api/profil-perusahaan/", {"nama": "PT Uji", "jumlah_tenaga_kerja_l": 10,
                                                                     "jumlah_tenaga_kerja_p": 2}, format="json")
        self.assertEqual(r.data["jumlah_tenaga_kerja"], 12)

    def test_reminder_command(self):
        today = timezone.localdate()
        Sertifikasi.objects.create(user=self.pekerja, nama="SIO Forklift", berlaku_sampai=today + timedelta(days=30))
        out = StringIO()
        call_command("kirim_pengingat_k3", stdout=out)
        self.assertIn("1 perorangan", out.getvalue())
        self.assertTrue(Notification.objects.filter(penerima=self.pekerja, judul__icontains="SIO").exists())
        self.assertTrue(Notification.objects.filter(penerima=self.hse, judul__icontains="kepatuhan").exists())


class LogoPerusahaanTest(BaseAPITest):
    """Logo kop dokumen: hanya tim HSE, hanya gambar PNG/JPG/WEBP <= 2 MB."""

    def gambar(self, fmt="PNG", nama="logo.png"):
        import io
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        buf = io.BytesIO()
        Image.new("RGB", (64, 32), (10, 115, 70)).save(buf, fmt)
        return SimpleUploadedFile(nama, buf.getvalue(), content_type=f"image/{fmt.lower()}")

    def setUp(self):
        super().setUp()
        import tempfile
        from django.test import override_settings
        self._media = override_settings(MEDIA_ROOT=tempfile.mkdtemp())
        self._media.enable()

    def tearDown(self):
        self._media.disable()
        super().tearDown()

    def test_hse_uploads_replaces_and_deletes_logo(self):
        c = self.client_for(self.hse)
        r = c.post("/api/profil-perusahaan/logo/", {"logo": self.gambar()}, format="multipart")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertTrue(r.data["logo_url"].startswith("/media/logo/logo-perusahaan"))
        r2 = c.post("/api/profil-perusahaan/logo/", {"logo": self.gambar("JPEG", "logo.jpg")}, format="multipart")
        self.assertIn(".jpg", r2.data["logo_url"])
        self.assertTrue(self.client_for(self.pekerja).get("/api/profil-perusahaan/").data["logo_url"])
        self.assertEqual(c.delete("/api/profil-perusahaan/logo/").data["logo_url"], "")

    def test_non_hse_and_bad_files_rejected(self):
        self.assertEqual(self.client_for(self.pekerja).post(
            "/api/profil-perusahaan/logo/", {"logo": self.gambar()}, format="multipart").status_code, 403)
        from django.core.files.uploadedfile import SimpleUploadedFile
        palsu = SimpleUploadedFile("logo.png", b"bukan gambar", content_type="image/png")
        r = self.client_for(self.hse).post("/api/profil-perusahaan/logo/", {"logo": palsu}, format="multipart")
        self.assertEqual(r.status_code, 400)
        gif = self.gambar("GIF", "logo.gif")
        self.assertEqual(self.client_for(self.hse).post(
            "/api/profil-perusahaan/logo/", {"logo": gif}, format="multipart").status_code, 400)


class RiwayatDokumenTest(BaseAPITest):
    """Daftar induk: setiap perubahan tercatat, file versi lama tidak hilang, revisi wajib beralasan."""

    def setUp(self):
        super().setUp()
        import tempfile
        from django.test import override_settings
        self._media = override_settings(MEDIA_ROOT=tempfile.mkdtemp())
        self._media.enable()
        self.c = self.client_for(self.hse)
        r = self.c.post("/api/dokumen-smk3/", {
            "kode": "IZN-FL-01", "judul": "Riksa uji forklift", "jenis": "IZIN", "elemen": 7,
            "tanggal_berlaku": "2025-11-11", "tanggal_tinjau": "2026-11-11", "distribusi": "Asli: HSE",
            "file": self.bukti("riksa-forklift.pdf")}, format="multipart")
        self.assertEqual(r.status_code, 201, r.data)
        self.url = f"/api/dokumen-smk3/{r.data['id']}/"

    def tearDown(self):
        self._media.disable()
        super().tearDown()

    def berkas(self, isi):
        from django.core.files.uploadedfile import SimpleUploadedFile
        return SimpleUploadedFile("sertifikat.pdf", isi, content_type="application/pdf")

    def test_create_logs_terbit_and_distribusi_saved(self):
        d = self.c.get(self.url).data
        self.assertEqual(d["distribusi"], "Asli: HSE")
        self.assertEqual([x["jenis"] for x in d["riwayat"]], ["TERBIT"])

    def test_renewal_with_file_keeps_old_certificate(self):
        self.c.patch(self.url, {"file": self.berkas(b"lama")}, format="multipart")
        data = {"revisi": 1, "tanggal_berlaku": "2026-11-20", "tanggal_tinjau": "2027-11-20",
                "ringkasan_perubahan": "Perpanjangan riksa uji oleh PJK3"}
        # perpanjangan tanpa sertifikat baru -> ditolak, dokumen tidak berubah
        r = self.c.patch(self.url, data, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("file", r.data)
        self.assertEqual(self.c.get(self.url).data["revisi"], 0)
        # data + sertifikat baru dalam satu permintaan
        r = self.c.patch(self.url, {**data, "file": self.berkas(b"baru")}, format="multipart")
        self.assertEqual(r.status_code, 200, r.data)
        riw = self.c.get(self.url).data["riwayat"]
        # unggahan file pertama digabung ke catatan TERBIT
        self.assertEqual([x["jenis"] for x in riw], ["REVISI", "TERBIT"])
        self.assertIn("Perpanjangan riksa uji", riw[0]["ringkasan"])
        self.assertIn("file diganti", riw[0]["ringkasan"])
        self.assertTrue(riw[0]["file"] and riw[1]["file"])
        self.assertNotEqual(riw[0]["file"], riw[1]["file"])  # sertifikat lama tetap ada di riwayat

    def test_revision_needs_summary_and_cannot_go_down(self):
        r = self.c.patch(self.url, {"revisi": 1}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("ringkasan_perubahan", r.data)
        self.c.patch(self.url, {"revisi": 2, "ringkasan_perubahan": "Update", "file": self.berkas(b"r2")}, format="multipart")
        self.assertEqual(self.c.get(self.url).data["revisi"], 2)
        self.assertEqual(self.c.patch(self.url, {"revisi": 1, "ringkasan_perubahan": "x"}, format="json").status_code, 400)

    def test_withdraw_and_extend_types(self):
        self.assertEqual(self.c.patch(self.url, {"tanggal_tinjau": "2027-01-31"}, format="json").status_code, 400)
        self.c.patch(self.url, {"tanggal_tinjau": "2027-01-31", "file": self.berkas(b"x")}, format="multipart")
        # dicabut tanpa bukti -> ditolak, tetap berlaku
        r = self.c.patch(self.url, {"dicabut": True, "ringkasan_perubahan": "Forklift dijual"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("bukti_cabut", r.data)
        self.assertFalse(self.c.get(self.url).data["dicabut"])
        r = self.c.patch(self.url, {"dicabut": True, "ringkasan_perubahan": "Forklift dijual",
                                    "bukti_cabut": self.berkas(b"berita acara")}, format="multipart")
        self.assertEqual(r.status_code, 200, r.data)
        self.c.patch(self.url, {"catatan": "tidak dicatat"}, format="json")
        d = self.c.get(self.url).data
        self.assertEqual([x["jenis"] for x in d["riwayat"]], ["CABUT", "PERPANJANGAN", "TERBIT"])
        self.assertIn("cabut", d["riwayat"][0]["file"])  # catatan CABUT menyimpan bukti pencabutan
        # diberlakukan kembali wajib file dokumen baru; bukti cabut lama tetap di riwayat
        self.assertEqual(self.c.patch(self.url, {"dicabut": False}, format="json").status_code, 400)
        r = self.c.patch(self.url, {"dicabut": False, "file": self.berkas(b"baru")}, format="multipart")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertIsNone(r.data["bukti_cabut"])
        self.assertEqual(r.data["riwayat"][0]["jenis"], "AKTIF")

    def test_non_hse_cannot_change(self):
        self.assertEqual(self.client_for(self.pekerja).patch(self.url, {"judul": "x"}, format="json").status_code, 403)


class KosongkanDataTest(BaseAPITest):
    """python manage.py kosongkan_data: hapus semua data K3, akun & profil perusahaan tetap."""

    def test_wipes_data_keeps_accounts_and_master(self):
        import tempfile
        from django.test import override_settings
        from apps.accounts.models import User
        from apps.compliance.models import CompanyProfile
        from apps.incidents.models import Incident
        from apps.inspections.models import ChecklistTemplate

        self.client_for(self.pekerja).post("/api/incidents/", self.incident_payload(), format="json")
        self.assertEqual(Incident.objects.count(), 1)
        ChecklistTemplate.objects.all().delete()
        akun = User.objects.count()
        with override_settings(BASE_DIR=tempfile.mkdtemp() + "/backend"):
            call_command("kosongkan_data", "--ya", "--tanpa-cadangan", stdout=StringIO())
        self.assertEqual(Incident.objects.count(), 0)
        self.assertEqual(Notification.objects.count(), 0)
        self.assertEqual(User.objects.count(), akun)
        self.assertEqual(CompanyProfile.objects.count(), 1)
        self.assertTrue(ChecklistTemplate.objects.exists())  # template bawaan dikembalikan
        # nomor mulai lagi dari 0001
        r = self.client_for(self.pekerja).post("/api/incidents/", self.incident_payload(), format="json")
        self.assertTrue(r.data["nomor"].endswith("-0001"), r.data["nomor"])


class DokumenStandarTest(BaseAPITest):
    """Daftar dokumen standar SMK3 + status 'Belum ada file' sampai file yang disahkan diunggah."""

    def test_fill_standard_list_and_first_upload(self):
        from apps.compliance.dokumen_standar import DOKUMEN_STANDAR
        c = self.client_for(self.hse)
        self.assertEqual(self.client_for(self.pekerja).post("/api/dokumen-smk3/isi-standar/").status_code, 403)
        r = c.post("/api/dokumen-smk3/isi-standar/")
        self.assertEqual(r.data, {"dibuat": len(DOKUMEN_STANDAR), "dilewati": 0})
        self.assertEqual(c.post("/api/dokumen-smk3/isi-standar/").data["dibuat"], 0)  # tidak dobel
        self.assertEqual(len({d[0] for d in DOKUMEN_STANDAR}), len(DOKUMEN_STANDAR))  # kode unik
        k = {x["elemen"]: x for x in c.get("/api/dokumen-smk3/kesiapan/").data}
        self.assertTrue(all(k[e]["jumlah"] > 0 and k[e]["berlaku"] == 0 for e in range(1, 13)))

        doc = c.get("/api/dokumen-smk3/", {"search": "K3-KEB-01"}).data["results"][0]
        url = f"/api/dokumen-smk3/{doc['id']}/"
        self.assertEqual(doc["status"], "BELUM_ADA")
        self.assertEqual(doc["riwayat"], [])
        self.assertIn("Isi minimal", doc["catatan"])
        # mengisi tanggal tanpa file ditolak; file tanpa tanggal berlaku juga ditolak
        self.assertEqual(c.patch(url, {"tanggal_berlaku": "2026-12-01"}, format="json").status_code, 400)
        self.assertEqual(c.patch(url, {"file": self.bukti()}, format="multipart").status_code, 400)
        r = c.patch(url, {"tanggal_berlaku": "2026-12-01", "tanggal_tinjau": "2027-12-01", "file": self.bukti()},
                    format="multipart")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data["status"], "BERLAKU")
        self.assertEqual([x["jenis"] for x in r.data["riwayat"]], ["TERBIT"])
        # mengubah pemilik dokumen yang belum ada file tetap boleh
        lain = c.get("/api/dokumen-smk3/", {"search": "K3-PRO-01"}).data["results"][0]
        r = c.patch(f"/api/dokumen-smk3/{lain['id']}/", {"pemilik": "HSE Proyek"}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
