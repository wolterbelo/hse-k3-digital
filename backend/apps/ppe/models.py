"""
Alat Pelindung Diri (APD) - dasar: Permenakertrans No. PER.08/MEN/VII/2010.
Pengusaha wajib menyediakan APD sesuai SNI secara cuma-cuma dan mengelolanya
(identifikasi kebutuhan, pemilihan, pelatihan, penggunaan, perawatan, penyimpanan, pemusnahan, pembinaan).

Tabel ini mencatat serah-terima APD ke pekerja + jadwal penggantian.
Pekerja mengonfirmasi penerimaan dari HP / web sebagai tanda terima.
"""
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import NumberedModel


class ApdIssue(NumberedModel):
    NUMBER_PREFIX = "APD"
    KATEGORI = [
        ("KEPALA", "Pelindung kepala"),
        ("MATA_MUKA", "Pelindung mata & muka"),
        ("TELINGA", "Pelindung telinga"),
        ("PERNAPASAN", "Pelindung pernapasan"),
        ("TANGAN", "Pelindung tangan"),
        ("KAKI", "Pelindung kaki"),
        ("PAKAIAN", "Pakaian pelindung"),
        ("JATUH", "Alat pelindung jatuh perorangan"),
        ("PELAMPUNG", "Pelampung"),
    ]
    ALASAN = [("BARU", "Pekerja baru / kebutuhan baru"), ("RUSAK", "Pengganti rusak"),
              ("HILANG", "Pengganti hilang"), ("BERKALA", "Penggantian berkala")]

    penerima = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="apd")
    kategori = models.CharField(max_length=12, choices=KATEGORI)
    nama_item = models.CharField(max_length=150, help_text="mis. Safety shoes, Earplug, Full body harness")
    merek_tipe = models.CharField("Merek / tipe / SNI", max_length=150, blank=True)
    ukuran = models.CharField(max_length=20, blank=True)
    jumlah = models.PositiveSmallIntegerField(default=1)
    tanggal_serah = models.DateField(db_index=True)
    umur_pakai_bulan = models.PositiveSmallIntegerField("Umur pakai (bulan)", null=True, blank=True)
    alasan = models.CharField(max_length=10, choices=ALASAN, default="BARU")
    catatan = models.TextField(blank=True)
    diserahkan_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                        blank=True, related_name="+")
    diterima_pada = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Serah Terima APD"
        verbose_name_plural = "Serah Terima APD"
        ordering = ("-tanggal_serah",)

    @property
    def ganti_berikut(self):
        if not self.umur_pakai_bulan:
            return None
        return self.tanggal_serah + timedelta(days=round(self.umur_pakai_bulan * 30.4))

    @property
    def status_ganti(self):
        g = self.ganti_berikut
        if not g:
            return "-"
        today = timezone.localdate()
        if g < today:
            return "JATUH_TEMPO"
        if g <= today + timedelta(days=30):
            return "SEGERA"
        return "OK"
