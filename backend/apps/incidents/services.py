"""Logika bisnis laporan insiden - dipakai oleh API biasa maupun sinkronisasi offline."""
from django.utils import timezone

from apps.core.permissions import HSE_OFFICER, MANAJEMEN, PENGAWAS
from apps.notifications.services import notify, users_by_role

from . import pelaporan as lapor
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
    r = lapor.ringkasan(incident)
    if r["wajib_lapor"] or r["klaim_bpjs"]:
        tujuan = " & ".join(x for x, y in (("Disnaker", r["wajib_lapor"]), ("BPJS Ketenagakerjaan", r["klaim_bpjs"])) if y)
        notify(users_by_role(HSE_OFFICER), judul=f"WAJIB LAPOR {incident.nomor} ke {tujuan}",
               pesan=(f"{incident.judul}\nBatas laporan Tahap I: "
                      f"{timezone.localtime(r['batas_tahap1']):%d-%m-%Y %H:%M} (2x24 jam sejak kejadian)."),
               prioritas="TINGGI", terkait=incident)
