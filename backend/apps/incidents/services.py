"""Logika bisnis laporan insiden - dipakai oleh API biasa maupun sinkronisasi offline."""
from apps.core.permissions import HSE_OFFICER, MANAJEMEN, PENGAWAS
from apps.notifications.services import notify, users_by_role

from .models import IncidentLog


def after_incident_created(incident):
    IncidentLog.objects.create(incident=incident, oleh=incident.pelapor, ke_status=incident.status,
                               catatan="Laporan dibuat")
    serius = incident.tingkat_keparahan in ("TINGGI", "KRITIS") or incident.kategori in ("LTI", "FATALITY", "FIRE")
    penerima = users_by_role(HSE_OFFICER, PENGAWAS, *( [MANAJEMEN] if serius else [] ))
    notify(
        penerima,
        judul=f"Laporan {incident.get_kategori_display()} baru: {incident.nomor}",
        pesan=(
            f"{incident.judul}\nLokasi: {incident.lokasi or '-'}\n"
            f"Keparahan: {incident.get_tingkat_keparahan_display()}\nPelapor: {incident.pelapor.nama}"
        ),
        prioritas="TINGGI" if serius else "NORMAL",
        terkait=incident,
    )
