"""
Kirim pengingat CAPA yang mendekati / melewati tenggat.
Jalankan tiap pagi via cron / Task Scheduler:
    python manage.py kirim_pengingat_capa
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.capa.models import CorrectiveAction
from apps.core.permissions import HSE_OFFICER
from apps.notifications.services import notify, users_by_role


class Command(BaseCommand):
    help = "Kirim pengingat CAPA H-2 dan yang sudah terlambat"

    def handle(self, *args, **opts):
        today = timezone.localdate()
        open_qs = CorrectiveAction.objects.filter(status__in=["TERBUKA", "PROSES"]).select_related("pic")

        mendekati = open_qs.filter(tenggat__range=(today, today + timedelta(days=2)))
        for c in mendekati:
            notify([c.pic], f"Pengingat CAPA {c.nomor}", f"{c.judul}\nTenggat: {c.tenggat:%d-%m-%Y}", terkait=c)

        terlambat = list(open_qs.filter(tenggat__lt=today))
        for c in terlambat:
            notify([c.pic], f"CAPA TERLAMBAT {c.nomor}",
                   f"{c.judul}\nLewat {(today - c.tenggat).days} hari dari tenggat.", prioritas="TINGGI", terkait=c)
        if terlambat:
            daftar = "\n".join(f"- {c.nomor} ({c.pic.nama}) tenggat {c.tenggat:%d-%m}" for c in terlambat[:20])
            notify(users_by_role(HSE_OFFICER), f"{len(terlambat)} CAPA terlambat", daftar, prioritas="TINGGI")

        self.stdout.write(self.style.SUCCESS(f"Pengingat: {mendekati.count()} mendekati, {len(terlambat)} terlambat"))
