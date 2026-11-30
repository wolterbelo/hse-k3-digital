"""
Isi database dengan data contoh agar dashboard langsung terlihat hidup.
    python manage.py seed_demo           # tambah data contoh
    python manage.py seed_demo --reset   # hapus semua data K3 lalu isi ulang

Semua akun demo memakai password: hse12345
"""
import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Sertifikasi, User
from apps.capa.models import CorrectiveAction
from apps.compliance import demo as demo_k3
from apps.dashboard.models import ManHours
from apps.emergency.models import SOSAlert
from apps.incidents.models import Incident, IncidentLog
from apps.inspections.models import ChecklistTemplate, Inspection
from apps.inspections.services import after_inspection_created
from apps.iot.models import Device, SensorReading
from apps.notifications.models import Notification
from apps.ptw.models import PermitToWork, PTWApproval

PASSWORD = "hse12345"
# koordinat contoh: kawasan industri Cikarang
BASE_LAT, BASE_LNG = -6.2850, 107.1700

USERS = [
    ("admin", "Admin", "Sistem", "ADMIN", "IT"),
    ("hse", "Rina", "Wulandari", "HSE_OFFICER", "HSE"),
    ("pengawas", "Budi", "Santoso", "PENGAWAS", "Produksi"),
    ("manajer", "Agus", "Pratama", "MANAJEMEN", "Direksi"),
    ("pekerja1", "Joko", "Susilo", "PEKERJA", "Produksi"),
    ("pekerja2", "Dedi", "Kurniawan", "PEKERJA", "Maintenance"),
    ("pekerja3", "Siti", "Aminah", "PEKERJA", "Gudang"),
]

LOKASI = ["Area CNC Lt.1", "Gudang Bahan Baku", "Workshop Mold", "Area Loading Dock", "Ruang Kompresor",
          "WWTP / IPAL", "Panel Listrik Utama", "Area Las & Fabrikasi"]

TEMPLATES = [
    ("Inspeksi APAR Bulanan", "APAR", [
        "APAR tersedia di titik yang ditentukan", "Jarum tekanan di zona hijau", "Segel & pin pengaman utuh",
        "Selang & nozzle tidak retak", "Label inspeksi bulanan terisi", "Akses APAR tidak terhalang",
    ]),
    ("Kepatuhan APD Area Produksi", "APD", [
        "Helm keselamatan dipakai", "Kacamata safety dipakai saat operasi mesin", "Sepatu safety dipakai",
        "Earplug/earmuff di area bising", "Sarung tangan sesuai pekerjaan", "Tidak memakai pakaian longgar dekat mesin",
    ]),
    ("Housekeeping 5R", "HOUSEKEEPING", [
        "Jalur evakuasi bebas hambatan", "Lantai bersih dari oli / coolant", "Material tersusun rapi & berlabel",
        "Sampah dipilah sesuai jenis", "Kabel tidak melintang di jalur jalan",
    ]),
    ("Inspeksi Mesin CNC", "MESIN", [
        "Pintu pengaman / interlock berfungsi", "Tombol emergency stop berfungsi", "Tidak ada kebocoran coolant",
        "Grounding mesin terpasang", "Lampu kerja menyala", "SOP mesin terpasang di dekat mesin",
    ]),
]

INSIDEN = [
    ("UNSAFE_CONDITION", "RENDAH", "Tumpahan coolant di lantai dekat mesin CNC", "Lantai licin, berpotensi terpeleset."),
    ("UNSAFE_ACT", "SEDANG", "Operator tidak memakai kacamata saat gerinda", "Teguran langsung di tempat."),
    ("NEAR_MISS", "TINGGI", "Forklift hampir menabrak pejalan kaki", "Pejalan kaki melintas di jalur forklift."),
    ("UNSAFE_CONDITION", "SEDANG", "Kabel panel terkelupas", "Kabel di dekat panel 3 terkelupas & terbuka."),
    ("FIRST_AID", "RENDAH", "Jari tergores chip logam", "Ditangani P3K, plester & antiseptik."),
    ("NEAR_MISS", "SEDANG", "Material jatuh dari rak", "Plat baja jatuh dari rak level 3, tidak ada korban."),
    ("UNSAFE_CONDITION", "RENDAH", "APAR terhalang palet", "Akses APAR B-2 tertutup palet kayu."),
    ("MEDICAL", "SEDANG", "Iritasi mata terkena geram", "Dirujuk ke klinik, kembali bekerja hari yang sama."),
    ("PROPERTY_DAMAGE", "SEDANG", "Tool holder patah karena tabrakan spindle", "Salah setting offset program."),
    ("UNSAFE_ACT", "RENDAH", "Merokok di area gudang", "Melanggar area dilarang merokok."),
    ("ENVIRONMENT", "SEDANG", "Ceceran oli bekas di area IPAL", "Drum oli bekas bocor."),
    ("LTI", "TINGGI", "Kaki tertimpa mold saat pemindahan", "Mold 80 kg tergelincir dari hand pallet."),
]


class Command(BaseCommand):
    help = "Isi data contoh HSE K3"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Hapus data K3 lama terlebih dahulu")

    @transaction.atomic
    def handle(self, *args, **opts):
        random.seed(42)
        if opts["reset"]:
            demo_k3.reset()
            for M in (Notification, SensorReading, Device, SOSAlert, CorrectiveAction, Inspection,
                      ChecklistTemplate, PTWApproval, PermitToWork, IncidentLog, Incident, ManHours, Sertifikasi):
                M.objects.all().delete()
            User.objects.filter(username__in=[u[0] for u in USERS]).delete()

        # template checklist berbasis peraturan & jenis limbah B3 (dihapus saat --reset)
        from apps.compliance.master import isi_master
        from apps.compliance.models import CompanyProfile
        from apps.environment.models import WasteType
        isi_master(WasteType, ChecklistTemplate, CompanyProfile)

        users = {}
        for username, first, last, role, dept in USERS:
            u, created = User.objects.get_or_create(username=username, defaults=dict(
                first_name=first, last_name=last, role=role, departemen=dept,
                email=f"{username}@contoh.co.id", no_hp="",
                is_staff=role == "ADMIN", is_superuser=role == "ADMIN",
            ))
            if created:
                u.set_password(PASSWORD)
                u.save()
            users[username] = u

        today = timezone.localdate()
        Sertifikasi.objects.get_or_create(user=users["hse"], nama="Ahli K3 Umum (AK3U)", defaults=dict(
            nomor="AK3U/2024/0012", penerbit="Kemnaker RI", berlaku_sampai=today + timedelta(days=700)))
        Sertifikasi.objects.get_or_create(user=users["pekerja2"], nama="SIO Operator Forklift", defaults=dict(
            nomor="SIO-FL-2023-889", penerbit="Disnaker", berlaku_sampai=today + timedelta(days=40)))
        Sertifikasi.objects.get_or_create(user=users["pengawas"], nama="Petugas P3K", defaults=dict(
            nomor="P3K-2022-117", penerbit="Disnaker", berlaku_sampai=today - timedelta(days=10)))

        # man-hours 12 bulan terakhir tahun berjalan
        for m in range(1, today.month + 1):
            ManHours.objects.get_or_create(periode=today.replace(month=m, day=1), defaults=dict(
                jumlah_pekerja=45, total_jam=45 * 8 * 22 + random.randint(-400, 400)))

        tpls = []
        for nama, tipe, items in TEMPLATES:
            t, _ = ChecklistTemplate.objects.get_or_create(nama=nama, tipe=tipe,
                                                           defaults={"items": [{"item": i} for i in items]})
            tpls.append(t)

        now = timezone.localtime()
        pekerja = [users["pekerja1"], users["pekerja2"], users["pekerja3"]]
        statuses = ["DILAPORKAN", "DIVERIFIKASI", "INVESTIGASI", "SELESAI", "SELESAI", "SELESAI"]
        # tersebar sepanjang tahun berjalan
        n_insiden = 0
        for month in range(1, today.month + 1):
            for _ in range(random.randint(2, 5)):
                kat, sev, judul, desk = random.choice(INSIDEN[:-1])
                day = random.randint(1, 28)
                waktu = now.replace(month=month, day=min(day, today.day if month == today.month else 28),
                                    hour=random.randint(7, 17))
                if waktu > now:  # jangan sampai ada laporan di masa depan
                    waktu = now - timedelta(hours=random.randint(1, 48))
                st = "DILAPORKAN" if month == today.month and random.random() < 0.5 else random.choice(statuses[1:])
                inc = Incident.objects.create(
                    pelapor=random.choice(pekerja), kategori=kat, tingkat_keparahan=sev, judul=judul,
                    deskripsi=desk, lokasi=random.choice(LOKASI), waktu_kejadian=waktu, status=st,
                    latitude=BASE_LAT + random.uniform(-0.002, 0.002),
                    longitude=BASE_LNG + random.uniform(-0.002, 0.002),
                    diverifikasi_oleh=users["hse"] if st != "DILAPORKAN" else None,
                    diverifikasi_pada=waktu + timedelta(hours=3) if st != "DILAPORKAN" else None,
                )
                IncidentLog.objects.create(incident=inc, oleh=inc.pelapor, ke_status="DILAPORKAN",
                                           catatan="Laporan dibuat")
                n_insiden += 1
                if st in ("INVESTIGASI", "SELESAI") and sev != "RENDAH":
                    CorrectiveAction.objects.create(
                        sumber_tipe="INSIDEN", incident=inc, pic=users["pengawas"], dibuat_oleh=users["hse"],
                        judul=f"Perbaikan: {judul}"[:200], tindakan="Lakukan perbaikan & toolbox meeting",
                        tenggat=(waktu + timedelta(days=14)).date(),
                        status="TERVERIFIKASI" if st == "SELESAI" else "PROSES",
                    )
        # 1 LTI ~ 45 hari lalu
        kat, sev, judul, desk = INSIDEN[-1]
        lti_time = now - timedelta(days=45)
        if lti_time.year == today.year:
            Incident.objects.create(
                pelapor=users["pengawas"], kategori=kat, tingkat_keparahan=sev, judul=judul, deskripsi=desk,
                lokasi="Workshop Mold", waktu_kejadian=lti_time, status="SELESAI", nama_korban="Dedi K.",
                hari_hilang=4, latitude=BASE_LAT, longitude=BASE_LNG, diverifikasi_oleh=users["hse"],
                akar_masalah="Hand pallet tidak dilengkapi pengunci; prosedur pemindahan mold belum ada.",
            )

        # inspeksi
        for month in range(1, today.month + 1):
            for _ in range(random.randint(2, 4)):
                t = random.choice(tpls)
                checklist = []
                for it in t.items:
                    hasil = random.choices(["SESUAI", "TIDAK_SESUAI", "NA"], weights=[80, 15, 5])[0]
                    checklist.append({"item": it["item"], "hasil": hasil,
                                      "catatan": "Perlu perbaikan" if hasil == "TIDAK_SESUAI" else ""})
                tanggal = now.replace(month=month, day=random.randint(1, 28 if month != today.month else today.day))
                if tanggal > now:
                    tanggal = now - timedelta(hours=random.randint(1, 24))
                insp = Inspection.objects.create(
                    inspektur=random.choice([users["hse"], users["pengawas"]]), template=t, tipe=t.tipe,
                    lokasi=random.choice(LOKASI), tanggal=tanggal, checklist_json=checklist,
                    buat_capa_otomatis=month == today.month,
                )
                if month == today.month:
                    after_inspection_created(insp)

        # CAPA terlambat contoh
        CorrectiveAction.objects.create(
            sumber_tipe="LAINNYA", pic=users["pekerja2"], dibuat_oleh=users["hse"],
            judul="Pasang guard pada mesin bubut manual", tindakan="Pasang chuck guard & interlock",
            tenggat=today - timedelta(days=5), status="TERBUKA", prioritas="TINGGI",
        )

        # PTW
        ptw_data = [
            ("PANAS", "Pengelasan rangka mezzanine", "Area Las & Fabrikasi", "AKTIF"),
            ("KETINGGIAN", "Perbaikan atap gudang", "Gudang Bahan Baku", "DIAJUKAN"),
            ("LISTRIK", "Penggantian MCB panel utama", "Panel Listrik Utama", "DISETUJUI_PENGAWAS"),
            ("RUANG_TERBATAS", "Pembersihan bak equalisasi IPAL", "WWTP / IPAL", "SELESAI"),
            ("ANGKAT_BERAT", "Pemindahan mold 2 ton dengan crane", "Workshop Mold", "AKTIF"),
        ]
        for jenis, judul, lokasi, st in ptw_data:
            mulai = now - timedelta(hours=random.randint(1, 30))
            p = PermitToWork.objects.create(
                pemohon=random.choice(pekerja), jenis_pekerjaan=jenis, judul=judul, lokasi=lokasi,
                mulai=mulai, selesai=mulai + timedelta(hours=8), jumlah_pekerja=random.randint(2, 6),
                bahaya=["Percikan api", "Jatuh dari ketinggian"][: random.randint(1, 2)],
                pengendalian=["Fire watch", "Barikade area"], apd=["Helm", "Sepatu safety", "Sarung tangan"],
                status=st,
            )
            if st in ("DISETUJUI_PENGAWAS", "AKTIF", "SELESAI"):
                PTWApproval.objects.create(ptw=p, tahap="PENGAWAS", approver=users["pengawas"], keputusan="DISETUJUI")
            if st in ("AKTIF", "SELESAI"):
                PTWApproval.objects.create(ptw=p, tahap="HSE", approver=users["hse"], keputusan="DISETUJUI")

        # IoT
        dev, _ = Device.objects.get_or_create(device_id="GAS-IPAL-01", defaults=dict(
            nama="Gas Detector IPAL", lokasi="WWTP / IPAL", latitude=BASE_LAT - 0.001, longitude=BASE_LNG + 0.001))
        for i in range(24):
            SensorReading.objects.create(device=dev, parameter="H2S", nilai=round(random.uniform(0.2, 3.5), 2),
                                         satuan="ppm", waktu=now - timedelta(hours=i))

        # modul tambahan: HIRADC, JSA, pelatihan, toolbox, MCU, limbah B3, APD, drill, P2K3, dokumen SMK3
        demo_k3.seed(users)

        self.stdout.write(self.style.SUCCESS(
            f"Selesai: {len(USERS)} user, {n_insiden} insiden, {Inspection.objects.count()} inspeksi, "
            f"{PermitToWork.objects.count()} PTW, {CorrectiveAction.objects.count()} CAPA.\n"
            f"Login demo: admin / hse / pengawas / manajer / pekerja1  (password: {PASSWORD})\n"
            f"API key perangkat IoT {dev.device_id}: {dev.api_key}"
        ))
