"""
Pengingat kepatuhan K3 harian. Jadwalkan tiap pagi (cron / Task Scheduler), bersama kirim_pengingat_capa:
    python manage.py kirim_pengingat_k3

Yang diingatkan:
- sertifikat kompetensi (SIO, AK3, P3K, dll.) yang akan habis H-60, H-30, H-7, H-0 -> pemilik + HSE
- jadwal MCU berikutnya H-30, H-7, H-0                                          -> pekerja + HSE
- APD yang sudah waktunya diganti (tepat di hari jatuh tempo)                   -> penerima
- limbah B3 yang mendekati / melewati batas lama simpan                          -> HSE
- dokumen SMK3 yang harus ditinjau / diperpanjang                               -> HSE
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import Sertifikasi
from apps.compliance.models import ControlledDocument
from apps.core.permissions import ADMIN, HSE_OFFICER
from apps.environment.services import neraca
from apps.health.models import MedicalCheckup
from apps.notifications.services import notify, users_by_role
from apps.ppe.models import ApdIssue

HARI_PENGINGAT_SERTIFIKAT = (60, 30, 7, 0)
HARI_PENGINGAT_MCU = (30, 7, 0)


class Command(BaseCommand):
    help = "Kirim pengingat sertifikat, MCU, APD, limbah B3, dan dokumen SMK3"

    def handle(self, *args, **opts):
        today = timezone.localdate()
        hse = list(users_by_role(HSE_OFFICER, ADMIN))
        ringkas = []

        n = 0
        for hari in HARI_PENGINGAT_SERTIFIKAT:
            for s in Sertifikasi.objects.filter(berlaku_sampai=today + timedelta(days=hari)).select_related("user"):
                kapan = "HARI INI" if hari == 0 else f"{hari} hari lagi"
                notify([s.user], f"Sertifikat {s.nama} habis {kapan}",
                       f"No. {s.nomor or '-'} berlaku sampai {s.berlaku_sampai:%d-%m-%Y}. Segera perpanjang.",
                       prioritas="TINGGI" if hari <= 7 else "NORMAL", terkait=s)
                ringkas.append(f"- Sertifikat {s.nama} ({s.user.nama}) habis {s.berlaku_sampai:%d-%m-%Y}")
                n += 1

        terakhir = {}
        for m in MedicalCheckup.objects.order_by("pekerja_id", "-tanggal").select_related("pekerja"):
            terakhir.setdefault(m.pekerja_id, m)
        for m in terakhir.values():
            if m.berlaku_sampai and (m.berlaku_sampai - today).days in HARI_PENGINGAT_MCU:
                notify([m.pekerja], "Jadwal pemeriksaan kesehatan (MCU)",
                       f"MCU berikutnya: {m.berlaku_sampai:%d-%m-%Y}. Hubungi tim HSE untuk jadwal.", terkait=m)
                ringkas.append(f"- MCU {m.pekerja.nama} jatuh tempo {m.berlaku_sampai:%d-%m-%Y}")
                n += 1

        for a in ApdIssue.objects.filter(umur_pakai_bulan__isnull=False).select_related("penerima"):
            if a.ganti_berikut == today:
                notify([a.penerima], f"Waktunya ganti APD: {a.nama_item}",
                       "Ajukan penggantian ke pengawas / tim HSE.", terkait=a)
                ringkas.append(f"- APD {a.nama_item} milik {a.penerima.nama} jatuh tempo ganti")
                n += 1

        for x in neraca():
            if x["status"] in ("SEGERA", "MELEWATI"):
                ringkas.append(f"- Limbah B3 {x['kode']} {x['nama']}: sisa {x['sisa']} {x['satuan']}, "
                               f"batas simpan {x['batas_simpan']:%d-%m-%Y}"
                               f"{' (SUDAH LEWAT)' if x['status'] == 'MELEWATI' else ''}")

        for d in ControlledDocument.objects.filter(dicabut=False, tanggal_tinjau__isnull=False):
            if d.status == "LEWAT_TINJAU" or (d.tanggal_tinjau - today).days in (30, 7):
                ringkas.append(f"- Dokumen {d.kode} {d.judul}: tinjau paling lambat {d.tanggal_tinjau:%d-%m-%Y}")

        if ringkas and hse:
            notify(hse, f"Pengingat kepatuhan K3 ({len(ringkas)} item)", "\n".join(ringkas[:40]),
                   prioritas="TINGGI" if any("LEWAT" in r for r in ringkas) else "NORMAL")

        self.stdout.write(self.style.SUCCESS(f"Pengingat terkirim: {n} perorangan, {len(ringkas)} item ke HSE"))
