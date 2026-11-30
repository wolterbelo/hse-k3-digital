from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from apps.emergency.models import SOSAlert
from apps.emergency.services import broadcast_sos

JEDA_ALARM_MENIT = 10  # cegah banjir notifikasi: 1 alarm per perangkat per 10 menit


def evaluate(parameter, nilai):
    """Bandingkan nilai sensor dengan ambang batas di settings.IOT_THRESHOLDS."""
    t = settings.IOT_THRESHOLDS.get(parameter.upper())
    if not t:
        return "NORMAL", ""
    if t["arah"] == "turun":
        status = "ALARM" if nilai <= t["alarm"] else "WARNING" if nilai <= t["warning"] else "NORMAL"
    else:
        status = "ALARM" if nilai >= t["alarm"] else "WARNING" if nilai >= t["warning"] else "NORMAL"
    return status, t["satuan"]


def handle_alarm(device, reading):
    since = timezone.now() - timedelta(minutes=JEDA_ALARM_MENIT)
    if SOSAlert.objects.filter(device=device, sumber="IOT", status__in=["AKTIF", "DITANGANI"],
                               created_at__gte=since).exists():
        return None
    jenis = "GAS" if reading.parameter in ("H2S", "CO", "LEL", "O2") else "LAINNYA"
    alert = SOSAlert.objects.create(
        sumber="IOT", device=device, jenis=jenis, lokasi=device.lokasi,
        latitude=device.latitude, longitude=device.longitude,
        pesan=f"Sensor {reading.parameter} = {reading.nilai} {reading.satuan} melewati ambang ALARM",
    )
    broadcast_sos(alert)
    return alert
