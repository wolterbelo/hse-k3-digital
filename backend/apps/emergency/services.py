from django.utils import timezone

from apps.core.permissions import ADMIN, HSE_OFFICER, MANAJEMEN, PENGAWAS
from apps.notifications.services import notify, users_by_role

TIM_TANGGAP = (HSE_OFFICER, PENGAWAS, MANAJEMEN, ADMIN)


def broadcast_sos(alert):
    """
    Kirim SOS ke SEMUA tim tanggap darurat (HSE Officer, Pengawas, Manajemen, Admin) lewat SEMUA kanal aktif
    (lonceng, push HP, WhatsApp, email) dengan prioritas DARURAT.
    Dipanggil saat SOS dibuat, dan diulang oleh perintah eskalasi_sos selama SOS belum ditangani.
    """
    ke = alert.jumlah_siaran + 1
    siapa = alert.pelapor.nama if alert.pelapor else (alert.device.nama if alert.device else "Sistem")
    maps = ""
    if alert.latitude and alert.longitude:
        maps = f"\nPeta: https://maps.google.com/?q={alert.latitude},{alert.longitude}"
    hp = f"\nHP pelapor: {alert.pelapor.no_hp}" if alert.pelapor and alert.pelapor.no_hp else ""
    if ke == 1:
        judul = f"SOS - {alert.get_jenis_display()}"
    else:
        menit = int((timezone.now() - alert.created_at).total_seconds() // 60)
        judul = f"SOS BELUM DITANGANI ({menit} menit) - {alert.get_jenis_display()}"
    penerima = users_by_role(*TIM_TANGGAP)
    if alert.pelapor_id:
        penerima = penerima.exclude(pk=alert.pelapor_id)
    notify(
        penerima,
        judul=judul,
        pesan=f"Dari: {siapa}\nLokasi: {alert.lokasi or '-'}\n{alert.pesan}{hp}{maps}",
        prioritas="DARURAT",
        terkait=alert,
    )
    type(alert).objects.filter(pk=alert.pk).update(jumlah_siaran=ke, terakhir_disiarkan=timezone.now())
    alert.jumlah_siaran, alert.terakhir_disiarkan = ke, timezone.now()


def kabari_sudah_ditangani(alert, oleh):
    """Beri tahu tim lain bahwa SOS sudah direspon, supaya tidak semua orang berangkat."""
    penerima = users_by_role(*TIM_TANGGAP).exclude(pk=oleh.pk)
    if alert.pelapor_id:
        penerima = penerima.exclude(pk=alert.pelapor_id)
    notify(penerima, f"SOS ditangani: {alert.get_jenis_display()}",
           f"{oleh.nama} sedang menangani SOS dari {alert.pelapor.nama if alert.pelapor else 'sensor'} "
           f"di {alert.lokasi or '-'}.", prioritas="TINGGI", terkait=alert)
