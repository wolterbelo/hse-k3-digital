"""
Eskalasi SOS: SOS yang masih AKTIF (belum ada yang menekan "Tangani") disiarkan ulang ke seluruh tim
tanggap darurat setiap SOS_ESKALASI_MENIT menit, maksimal SOS_ESKALASI_MAKS kali.

Jadwalkan SETIAP MENIT:
  Windows : schtasks /Create /SC MINUTE /MO 1 /TN "HSE Eskalasi SOS" /TR "...\\backend\\eskalasi.bat"
  Linux   : * * * * * cd /app && python manage.py eskalasi_sos
"""
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils import timezone

from apps.emergency.models import SOSAlert
from apps.emergency.services import broadcast_sos


class Command(BaseCommand):
    help = "Kirim ulang SOS yang belum ditangani"

    def handle(self, *args, **opts):
        jeda = timedelta(minutes=settings.SOS_ESKALASI_MENIT)
        batas = timezone.now() - jeda
        qs = SOSAlert.objects.filter(status="AKTIF", jumlah_siaran__lt=settings.SOS_ESKALASI_MAKS).filter(
            Q(terakhir_disiarkan__lte=batas) | Q(terakhir_disiarkan__isnull=True, created_at__lte=batas)
        ).select_related("pelapor", "device")
        n = 0
        for alert in qs:
            broadcast_sos(alert)
            n += 1
        self.stdout.write(f"Eskalasi SOS: {n} SOS disiarkan ulang")
