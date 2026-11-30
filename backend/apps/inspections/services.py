from datetime import timedelta

from django.utils import timezone

from apps.core.permissions import HSE_OFFICER
from apps.notifications.services import notify, users_by_role

from .models import HASIL_TIDAK

HARI_TENGGAT_DEFAULT = 7


def after_inspection_created(inspection):
    """Buat CAPA otomatis untuk setiap temuan TIDAK_SESUAI, lalu kabari HSE bila skor rendah."""
    from apps.capa.models import CorrectiveAction  # hindari circular import

    if inspection.buat_capa_otomatis:
        tenggat = timezone.localdate() + timedelta(days=HARI_TENGGAT_DEFAULT)
        for row in inspection.checklist_json:
            if row.get("hasil") == HASIL_TIDAK:
                CorrectiveAction.objects.create(
                    sumber_tipe="INSPEKSI",
                    inspection=inspection,
                    pic=inspection.inspektur,
                    judul=f"Temuan: {row['item']}"[:200],
                    tindakan=row.get("catatan") or "Tindak lanjuti temuan inspeksi",
                    tenggat=tenggat,
                    dibuat_oleh=inspection.inspektur,
                )

    if inspection.skor < 70 and inspection.jumlah_temuan:
        notify(
            users_by_role(HSE_OFFICER),
            judul=f"Skor inspeksi rendah: {inspection.nomor} ({inspection.skor}%)",
            pesan=f"{inspection.get_tipe_display()} di {inspection.lokasi} - {inspection.jumlah_temuan} temuan.",
            prioritas="TINGGI",
            terkait=inspection,
        )
