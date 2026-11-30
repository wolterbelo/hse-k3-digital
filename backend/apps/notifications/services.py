"""
Sistem Push Notifikasi - satu pintu untuk semua modul.

Contoh pemakaian:
    from apps.notifications.services import notify, users_by_role
    notify(users_by_role("HSE_OFFICER"), "Laporan bahaya baru", "...", terkait=incident)

Catatan production: pengiriman di sini berjalan sinkron (langsung).
Untuk skala besar pindahkan pemanggilan provider ke background worker (Celery / RQ).
"""
import logging

from django.conf import settings
from django.contrib.auth import get_user_model

from .models import Notification
from .providers import PROVIDERS, SkipSend

log = logging.getLogger("hse")


def users_by_role(*roles):
    User = get_user_model()
    return User.objects.filter(role__in=roles, is_active=True)


def notify(users, judul, pesan, prioritas="NORMAL", terkait=None, kanal=None):
    """
    Kirim notifikasi ke banyak user lewat semua kanal yang aktif.
    - Selalu membuat 1 notifikasi IN_APP (muncul di lonceng web/mobile).
    - Lalu mencoba setiap kanal eksternal di settings.NOTIF_CHANNELS.
    Return: jumlah notifikasi in-app yang dibuat.
    """
    kanal_aktif = kanal or settings.NOTIF_CHANNELS
    terkait_tipe = terkait._meta.model_name if terkait is not None else ""
    terkait_id = str(terkait.pk) if terkait is not None else ""
    data = {"tipe": terkait_tipe, "id": terkait_id}

    seen = set()
    count = 0
    for user in users:
        if user.pk in seen:
            continue
        seen.add(user.pk)

        Notification.objects.create(
            penerima=user, kanal="IN_APP", judul=judul, pesan=pesan, prioritas=prioritas,
            terkait_tipe=terkait_tipe, terkait_id=terkait_id,
        )
        count += 1

        for k in kanal_aktif:
            provider = PROVIDERS.get(k)
            if not provider:
                continue
            status, err = "TERKIRIM", ""
            try:
                provider.send(user, judul, pesan, prioritas, data)
            except SkipSend as e:
                status, err = "DILEWATI", str(e)
            except Exception as e:  # jangan sampai gagal kirim WA membatalkan laporan
                status, err = "GAGAL", str(e)
                log.warning("Gagal kirim %s ke %s: %s", k, user.username, e)
            if k != "CONSOLE":
                Notification.objects.create(
                    penerima=user, kanal=k, judul=judul, pesan=pesan, prioritas=prioritas,
                    status=status, error=err, dibaca=True,
                    terkait_tipe=terkait_tipe, terkait_id=terkait_id,
                )
    return count
