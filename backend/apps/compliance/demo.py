"""Data contoh untuk modul tambahan K3 (dipanggil dari seed_demo). Hanya mengisi bila tabel masih kosong."""
import random
from datetime import datetime, time, timedelta

from django.utils import timezone

from apps.accounts.models import User
from apps.emergency.models import EmergencyDrill
from apps.environment.models import WasteLog, WasteType
from apps.health.models import MedicalCheckup, WorkEnvMeasurement
from apps.ppe.models import ApdIssue
from apps.risk.models import Hiradc, Jsa
from apps.training.models import ToolboxAttendance, ToolboxMeeting, Training, TrainingParticipant

from .models import CompanyProfile, ControlledDocument, DocumentRevision, P2K3Meeting

MODELS = (ToolboxAttendance, ToolboxMeeting, TrainingParticipant, Training, Hiradc, Jsa, MedicalCheckup,
          WorkEnvMeasurement, WasteLog, ApdIssue, EmergencyDrill, P2K3Meeting, DocumentRevision, ControlledDocument)


def reset():
    for M in MODELS:
        M.objects.all().delete()


def seed(users):
    today = timezone.localdate()
    now = timezone.localtime()
    hse, pengawas, manajer = users["hse"], users["pengawas"], users["manajer"]
    pekerja = [users["pekerja1"], users["pekerja2"], users["pekerja3"]]
    semua = [pengawas, *pekerja]

    prof = CompanyProfile.get()
    if prof.nama == "PT. Nama Perusahaan":
        prof.nama = "PT. Contoh Manufaktur Presisi"
        prof.alamat = "Kawasan Industri Jababeka, Cikarang Utara, Kab. Bekasi, Jawa Barat"
        prof.kbli = "25920 - Jasa industri untuk berbagai pengerjaan khusus logam"
        prof.jumlah_tenaga_kerja_l, prof.jumlah_tenaga_kerja_p = 40, 5
        prof.pimpinan, prof.ahli_k3 = "Agus Pratama", "Rina Wulandari"
        prof.anggota_p2k3 = [
            {"nama": "Agus Pratama", "jabatan": "Direktur", "unsur": "PENGUSAHA", "posisi": "KETUA"},
            {"nama": "Rina Wulandari", "jabatan": "HSE Officer / Ahli K3 Umum", "unsur": "PENGUSAHA",
             "posisi": "SEKRETARIS"},
            {"nama": "Budi Santoso", "jabatan": "Supervisor Produksi", "unsur": "PENGUSAHA", "posisi": "ANGGOTA"},
            {"nama": "Joko Susilo", "jabatan": "Operator CNC", "unsur": "PEKERJA", "posisi": "ANGGOTA"},
            {"nama": "Dedi Kurniawan", "jabatan": "Teknisi Maintenance", "unsur": "PEKERJA", "posisi": "ANGGOTA"},
            {"nama": "Siti Aminah", "jabatan": "Staf Gudang", "unsur": "PEKERJA", "posisi": "ANGGOTA"},
        ]
        prof.save()

    if not Hiradc.objects.exists():
        Hiradc.objects.create(
            judul="HIRADC Area Produksi CNC & Workshop Mold", departemen="Produksi", area="Area CNC Lt.1",
            tanggal=today - timedelta(days=60), tanggal_tinjau=today + timedelta(days=300), status="DISETUJUI",
            dibuat_oleh=hse, disetujui_oleh=hse, disetujui_pada=now - timedelta(days=55),
            items=[
                {"kegiatan": "Operasi mesin CNC milling", "kondisi": "R", "bahaya": "Bagian mesin berputar",
                 "risiko": "Tangan terjepit / terpotong", "peluang": 3, "keparahan": 4,
                 "pengendalian": "Interlock pintu mesin, SOP operasi",
                 "rekomendasi": "Uji interlock harian, larangan sarung tangan longgar dekat spindle",
                 "hierarki": "Rekayasa teknik", "peluang_sisa": 1, "keparahan_sisa": 4, "pic": "Supervisor Produksi",
                 "regulasi": "Permenaker 38/2016"},
                {"kegiatan": "Operasi mesin CNC milling", "kondisi": "R", "bahaya": "Geram / chip logam terlempar",
                 "risiko": "Cedera mata", "peluang": 3, "keparahan": 3, "pengendalian": "Kacamata safety",
                 "rekomendasi": "Pasang pelindung transparan, inspeksi APD harian", "hierarki": "APD",
                 "peluang_sisa": 2, "keparahan_sisa": 2, "pic": "Supervisor Produksi", "regulasi": "Permenakertrans 08/2010"},
                {"kegiatan": "Pemindahan mold dengan hand pallet", "kondisi": "R", "bahaya": "Beban berat tergelincir",
                 "risiko": "Kaki tertimpa", "peluang": 3, "keparahan": 4, "pengendalian": "Sepatu safety",
                 "rekomendasi": "Pakai hand pallet dengan pengunci, buat IK pemindahan mold",
                 "hierarki": "Administrasi", "peluang_sisa": 2, "keparahan_sisa": 3, "pic": "Kepala Workshop",
                 "regulasi": ""},
                {"kegiatan": "Penggunaan kompresor udara", "kondisi": "R", "bahaya": "Kebisingan > NAB",
                 "risiko": "Gangguan pendengaran", "peluang": 4, "keparahan": 3, "pengendalian": "Ruang kompresor terpisah",
                 "rekomendasi": "Earmuff wajib di ruang kompresor, ukur kebisingan tahunan", "hierarki": "APD",
                 "peluang_sisa": 2, "keparahan_sisa": 3, "pic": "Maintenance", "regulasi": "Permenaker 5/2018"},
                {"kegiatan": "Penyimpanan oli & coolant", "kondisi": "R", "bahaya": "Bahan mudah terbakar",
                 "risiko": "Kebakaran", "peluang": 2, "keparahan": 5, "pengendalian": "APAR di area",
                 "rekomendasi": "Lemari khusus bahan mudah terbakar, larangan merokok", "hierarki": "Rekayasa teknik",
                 "peluang_sisa": 1, "keparahan_sisa": 5, "pic": "Gudang", "regulasi": "Permenakertrans 04/1980"},
                {"kegiatan": "Perbaikan panel listrik", "kondisi": "NR", "bahaya": "Tegangan listrik",
                 "risiko": "Tersengat listrik", "peluang": 2, "keparahan": 5, "pengendalian": "Teknisi berlisensi",
                 "rekomendasi": "LOTO wajib, PTW listrik", "hierarki": "Administrasi", "peluang_sisa": 1,
                 "keparahan_sisa": 5, "pic": "Maintenance", "regulasi": "Permenaker 12/2015"},
            ],
        )

    if not Jsa.objects.exists():
        Jsa.objects.create(
            pekerjaan="Penggantian spindle belt mesin CNC", lokasi="Area CNC Lt.1", departemen="Maintenance",
            tanggal=today - timedelta(days=3), apd=["Helm", "Kacamata safety", "Sarung tangan kerja", "Sepatu safety"],
            peralatan="Kunci L, kunci ring, gembok LOTO, tag LOTO", status="DISETUJUI", dibuat_oleh=pengawas,
            disetujui_oleh=hse, disetujui_pada=now - timedelta(days=2),
            langkah=[
                {"langkah": "Matikan mesin & pasang gembok + tag LOTO di panel", "bahaya": "Mesin hidup tiba-tiba",
                 "pengendalian": "Verifikasi energi nol dengan menekan tombol start", "pic": "Teknisi"},
                {"langkah": "Buka cover spindle", "bahaya": "Tepi tajam, sisa coolant licin",
                 "pengendalian": "Sarung tangan, lap coolant terlebih dahulu", "pic": "Teknisi"},
                {"langkah": "Lepas & ganti belt", "bahaya": "Jari terjepit puli",
                 "pengendalian": "Gunakan alat bantu, jangan memutar puli dengan tangan", "pic": "Teknisi"},
                {"langkah": "Pasang cover, lepas LOTO, uji jalan", "bahaya": "Orang lain masih di area mesin",
                 "pengendalian": "Pastikan area bersih & semua orang menjauh sebelum start", "pic": "Pengawas"},
            ],
        )

    if not Training.objects.exists():
        t = Training.objects.create(jenis="SAFETY_INDUCTION", judul="Safety Induction Karyawan Baru & Kontraktor",
                                    tanggal=today - timedelta(days=20), durasi_jam=2, instruktur="Rina Wulandari",
                                    lokasi="Ruang Meeting", materi="Kebijakan K3, jalur evakuasi, APD wajib, "
                                    "pelaporan bahaya, tanggap darurat", dibuat_oleh=hse)
        TrainingParticipant.objects.create(training=t, user=pekerja[2], nilai_pre=60, nilai_post=85)
        TrainingParticipant.objects.create(training=t, nama="Andi (CV Teknik Jaya)", perusahaan="CV Teknik Jaya",
                                           nilai_pre=55, nilai_post=80)
        t2 = Training.objects.create(jenis="PELATIHAN_K3", judul="Pelatihan Penggunaan APAR",
                                     tanggal=today - timedelta(days=8), durasi_jam=3, instruktur="Damkar Kab. Bekasi",
                                     lembaga="Dinas Pemadam Kebakaran", lokasi="Lapangan parkir",
                                     materi="Segitiga api, jenis APAR, teknik PASS, praktik pemadaman", dibuat_oleh=hse)
        for u in semua:
            TrainingParticipant.objects.create(training=t2, user=u, nilai_pre=random.randint(50, 70),
                                               nilai_post=random.randint(72, 95))

    if not ToolboxMeeting.objects.exists():
        topik = ["Bahaya bagian mesin berputar", "Housekeeping area CNC", "Penggunaan earplug di area bising",
                 "Pengangkatan manual yang benar", "Bahaya tumpahan coolant", "Prosedur LOTO"]
        for i, tp in enumerate(topik):
            hari = now - timedelta(days=i * 4)
            m = ToolboxMeeting.objects.create(
                waktu=hari.replace(hour=7, minute=30, second=0, microsecond=0) if i else now - timedelta(hours=1),
                lokasi=random.choice(["Area CNC Lt.1", "Workshop Mold", "Gudang Bahan Baku"]), topik=tp,
                materi=f"Pembahasan: {tp.lower()}. Diskusi temuan minggu lalu.", pemimpin=pengawas, durasi_menit=10,
                bahaya_hari_ini="Pekerjaan rutin produksi" if i else "Ada pekerjaan las di mezzanine")
            for u in pekerja[: random.randint(2, 3)] if i else pekerja[:1]:
                ToolboxAttendance.objects.create(meeting=m, user=u, cara=random.choice(["MANUAL", "HP"]))

    if not MedicalCheckup.objects.exists():
        for u, kel, rek in [(pekerja[0], "FIT", ""), (pekerja[1], "FIT_CATATAN", "Tidak bekerja di ketinggian"),
                            (pekerja[2], "FIT", ""), (pengawas, "FIT", "")]:
            tgl = today - timedelta(days=random.randint(200, 340))
            MedicalCheckup.objects.create(pekerja=u, jenis="BERKALA", tanggal=tgl, pemeriksa="Klinik Mitra Industri",
                                          kelaikan=kel, rekomendasi=rek, berlaku_sampai=tgl + timedelta(days=365),
                                          dibuat_oleh=hse)

    if not WorkEnvMeasurement.objects.exists():
        for lok, fak, par, nil, sat, nab, arah in [
            ("Ruang Kompresor", "FISIKA", "Kebisingan (8 jam/hari)", 91.2, "dBA", 85, "MAKS"),
            ("Area CNC Lt.1", "FISIKA", "Kebisingan (8 jam/hari)", 82.4, "dBA", 85, "MAKS"),
            ("Area CNC Lt.1", "PENCAHAYAAN", "Pencahayaan area mesin", 320, "lux", 300, "MIN"),
            ("Area Las & Fabrikasi", "KIMIA", "Debu / asap las", 2.1, "mg/m3", 5, "MAKS"),
        ]:
            WorkEnvMeasurement.objects.create(
                tanggal=today - timedelta(days=90), lokasi=lok, faktor=fak, parameter=par, nilai=nil, satuan=sat,
                nab=nab, arah=arah, pelaksana="Laboratorium PJK3 (contoh)", no_laporan="LAB/2026/0412",
                tindak_lanjut="Wajib earmuff, pasang peredam" if nil > nab and arah == "MAKS" else "",
                dibuat_oleh=hse)

    if not WasteLog.objects.exists():
        jenis = {w.kode: w for w in WasteType.objects.all()}
        if "B105d" in jenis:
            for d, j in [(70, 120), (45, 80), (20, 60)]:
                WasteLog.objects.create(jenis=jenis["B105d"], arah="MASUK", tanggal=today - timedelta(days=d),
                                        jumlah=j, sumber="Penggantian oli mesin CNC", kemasan="Drum 200 L",
                                        dibuat_oleh=hse)
            WasteLog.objects.create(jenis=jenis["B105d"], arah="KELUAR", tanggal=today - timedelta(days=30),
                                    jumlah=120, tujuan="PT Pengangkut Limbah Berizin (contoh)",
                                    no_manifest="FES-2026-000123", dibuat_oleh=hse)
        if "B110d" in jenis:
            WasteLog.objects.create(jenis=jenis["B110d"], arah="MASUK", tanggal=today - timedelta(days=85),
                                    jumlah=35, sumber="Majun bekas area produksi", kemasan="Jumbo bag",
                                    dibuat_oleh=hse)

    if not ApdIssue.objects.exists():
        for u in pekerja:
            ApdIssue.objects.create(penerima=u, kategori="KAKI", nama_item="Safety shoes", ukuran="42",
                                    tanggal_serah=today - timedelta(days=random.choice([100, 380])),
                                    umur_pakai_bulan=12, diserahkan_oleh=pengawas,
                                    diterima_pada=now - timedelta(days=90))
            ApdIssue.objects.create(penerima=u, kategori="TELINGA", nama_item="Earplug", jumlah=5,
                                    tanggal_serah=today - timedelta(days=10), umur_pakai_bulan=1,
                                    diserahkan_oleh=pengawas)

    if not EmergencyDrill.objects.exists():
        EmergencyDrill.objects.create(
            jenis="KEBAKARAN", tanggal=today - timedelta(days=40), lokasi="Seluruh area pabrik",
            skenario="Kebakaran kecil di gudang bahan mudah terbakar, evakuasi seluruh karyawan ke titik kumpul",
            koordinator=hse, jumlah_peserta=42, jam_alarm=time(10, 0), jam_berkumpul=time(10, 6),
            target_menit=5, pihak_luar="Damkar kawasan industri", hasil="CUKUP",
            temuan="Pintu darurat gudang terhalang palet; 2 orang tidak mendengar alarm di ruang kompresor",
            rekomendasi="Bebaskan pintu darurat, pasang lampu strobo alarm di ruang kompresor", dibuat_oleh=hse)

    if not P2K3Meeting.objects.exists():
        P2K3Meeting.objects.create(
            tanggal=now - timedelta(days=25), tempat="Ruang Meeting Lt.2", pimpinan_rapat="Agus Pratama",
            notulis="Rina Wulandari",
            peserta=[{"nama": a["nama"], "jabatan": a["jabatan"], "unsur": a["unsur"]} for a in prof.anggota_p2k3],
            agenda="1. Evaluasi statistik kecelakaan bulan lalu\n2. Hasil simulasi kebakaran\n3. Rencana pengukuran "
                   "lingkungan kerja",
            pembahasan="Terjadi 1 LTI di workshop mold akibat mold tergelincir dari hand pallet. Simulasi kebakaran "
                       "melewati target waktu evakuasi 1 menit.",
            keputusan=[
                {"uraian": "Ganti hand pallet dengan tipe berpengunci", "pic": str(pengawas.id),
                 "tenggat": str(today + timedelta(days=14))},
                {"uraian": "Pasang lampu strobo alarm di ruang kompresor", "pic": str(pekerja[1].id),
                 "tenggat": str(today + timedelta(days=21))},
            ],
            dibuat_oleh=hse,
        )

    if not ControlledDocument.objects.exists():
        docs = [
            ("KEB-K3-01", "Kebijakan K3 Perusahaan", "KEBIJAKAN", 1, 0, 700, "PP 50/2012"),
            ("REN-K3-2026", "Program & Rencana K3 Tahunan 2026", "RENCANA", 2, 0, 200, "PP 50/2012"),
            ("SOP-DOK-01", "Prosedur Pengendalian Dokumen", "PROSEDUR", 4, 1, 25, ""),
            ("SOP-IBPR-01", "Prosedur Identifikasi Bahaya & Penilaian Risiko", "PROSEDUR", 6, 0, 300, "PP 50/2012"),
            ("SOP-PTW-01", "Prosedur Izin Kerja Berbahaya", "PROSEDUR", 6, 2, 300, ""),
            ("SOP-DRT-01", "Prosedur Tanggap Darurat", "PROSEDUR", 6, 1, 300, "Kepmenaker 186/1999"),
            ("SOP-LAP-01", "Prosedur Pelaporan & Investigasi Kecelakaan", "PROSEDUR", 8, 0, 300,
             "Permenaker 03/1998"),
            ("SOP-B3-01", "Prosedur Pengelolaan Limbah B3", "PROSEDUR", 9, 0, 300, "PP 22/2021"),
            ("IZN-FL-01", "Riksa uji forklift FL-01", "IZIN", 6, 0, -5, "Permenaker 8/2020"),
            ("IZN-LST-01", "Riksa uji instalasi listrik", "IZIN", 6, 0, 120, "Permenaker 12/2015"),
            ("SOP-TRN-01", "Prosedur Pelatihan & Kompetensi K3", "PROSEDUR", 12, 0, 300, "PP 50/2012"),
        ]
        for kode, judul, jenis, el, rev, tinjau, dasar in docs:
            doc = ControlledDocument.objects.create(kode=kode, judul=judul, jenis=jenis, elemen=el, revisi=rev,
                                                    tanggal_berlaku=today - timedelta(days=180),
                                                    tanggal_tinjau=today + timedelta(days=tinjau), pemilik="HSE",
                                                    distribusi="Asli: HSE; salinan: Produksi, Gudang",
                                                    dasar_hukum=dasar)
            DocumentRevision.objects.create(dokumen=doc, jenis="TERBIT", revisi=rev, tanggal_berlaku=doc.tanggal_berlaku,
                                            tanggal_tinjau=doc.tanggal_tinjau, ringkasan="Data contoh")
