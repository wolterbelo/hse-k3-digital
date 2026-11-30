"""Neraca limbah B3 & peringatan masa simpan."""
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from .models import WasteType


def neraca(sampai=None):
    """
    Untuk setiap jenis limbah: total masuk, keluar, sisa di TPS, dan tanggal masuk tertua yang
    belum diserahkan (dihitung FIFO: limbah yang pertama masuk dianggap pertama keluar).
    """
    today = timezone.localdate()
    sampai = sampai or today
    hasil = []
    for jt in WasteType.objects.filter(aktif=True).prefetch_related("log"):
        logs = sorted((l for l in jt.log.all() if l.tanggal <= sampai), key=lambda l: (l.tanggal, l.created_at))
        masuk = sum((l.jumlah for l in logs if l.arah == "MASUK"), Decimal(0))
        keluar = sum((l.jumlah for l in logs if l.arah == "KELUAR"), Decimal(0))
        sisa = masuk - keluar

        tertua = None
        if sisa > 0:
            sisa_keluar = keluar
            for l in (l for l in logs if l.arah == "MASUK"):
                if sisa_keluar >= l.jumlah:
                    sisa_keluar -= l.jumlah
                    continue
                tertua = l.tanggal
                break

        batas = tertua + timedelta(days=jt.masa_simpan_hari) if tertua else None
        if batas is None:
            status = "KOSONG" if sisa <= 0 else "AMAN"
        elif batas < today:
            status = "MELEWATI"
        elif batas <= today + timedelta(days=14):
            status = "SEGERA"
        else:
            status = "AMAN"
        hasil.append({
            "jenis": str(jt.id), "kode": jt.kode, "nama": jt.nama, "satuan": jt.satuan,
            "masa_simpan_hari": jt.masa_simpan_hari, "masuk": float(masuk), "keluar": float(keluar),
            "sisa": float(sisa), "masuk_tertua": tertua, "batas_simpan": batas, "status": status,
        })
    return hasil
