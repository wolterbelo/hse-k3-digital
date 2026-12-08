"""
Pengingat batas 2x24 jam pelaporan kecelakaan (Disnaker & BPJS Ketenagakerjaan Tahap I / Tahap II).
Jalankan tiap jam (Panel Kontrol: tugas "Pengingat lapor kecelakaan"; server: cron tiap jam):
    python manage.py pengingat_lapor_kecelakaan

Tiap tahap pengingat hanya dikirim sekali per insiden: sisa <= 24 jam, sisa <= 6 jam, dan terlambat.
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils import timezone

from apps.core.permissions import HSE_OFFICER, MANAJEMEN
from apps.incidents import pelaporan as lapor
from apps.incidents.models import Incident
from apps.notifications.services import notify, users_by_role

TAHAP = [  # (kode, batas atas sisa jam, prioritas, judul)
    ("LEWAT", 0, "TINGGI", "TERLAMBAT LAPOR"),
    ("6J", 6, "TINGGI", "Sisa < 6 jam lapor"),
    ("24J", 24, "NORMAL", "Sisa < 24 jam lapor"),
]


class Command(BaseCommand):
    help = "Kirim pengingat batas 2x24 jam pelaporan kecelakaan ke Disnaker / BPJS Ketenagakerjaan"

    def handle(self, *args, **opts):
        sekarang = timezone.now()
        hse = list(users_by_role(HSE_OFFICER))
        dikirim = 0
        # Tahap I: kejadian 30 hari terakhir (data lama tidak dibanjiri pengingat);
        # Tahap II: kapan pun surat dokter sudah ada tetapi laporan Tahap II belum dicatat.
        qs = Incident.objects.exclude(status__in=["DITOLAK", "SELESAI"]).filter(
            Q(waktu_kejadian__gte=sekarang - timedelta(days=30))
            | Q(surat_dokter_pada__isnull=False, bpjs_tahap2_pada__isnull=True))
        for inc in qs:
            r = lapor.ringkasan(inc, sekarang)
            if not r["perlu_tindakan"]:
                continue
            sudah = set(inc.pengingat_lapor or [])
            baru = []
            for x in r["langkah"]:
                if x["status"] not in ("BERJALAN", "TERLAMBAT") or x["sisa_jam"] is None:
                    continue
                for i, (kode, ambang, prioritas, judul) in enumerate(TAHAP):
                    if x["sisa_jam"] <= ambang:
                        if f"{x['kunci']}:{kode}" not in sudah:
                            # tahap yang kurang mendesak tidak dikirim lagi setelah tahap ini terkirim
                            for k2, *_ in TAHAP[i:]:
                                sudah.add(f"{x['kunci']}:{k2}")
                            baru.append((x, kode, prioritas, judul))
                        break
            for x, kode, prioritas, judul in baru:
                batas = timezone.localtime(x["batas"])
                pesan = (f"{inc.judul}\n{x['label']} belum dicatat.\nBatas: {batas:%d-%m-%Y %H:%M}"
                         + ("" if kode == "LEWAT" else f" (sisa {max(x['sisa_jam'], 0):.0f} jam)")
                         + "\nCatat di web: Laporan insiden > detail > Pelaporan ke Instansi (unggah bukti).")
                penerima = hse + (list(users_by_role(MANAJEMEN)) if kode == "LEWAT" else [])
                notify(penerima, f"{judul}: {inc.nomor}", pesan, prioritas=prioritas, terkait=inc)
                dikirim += 1
            if baru:
                inc.pengingat_lapor = sorted(sudah)
                inc.save(update_fields=["pengingat_lapor"])
        self.stdout.write(self.style.SUCCESS(f"Pengingat pelaporan kecelakaan: {dikirim} dikirim"))
