"""
Pengelolaan Limbah B3 di sumber (penghasil) - dasar: PP No. 22 Tahun 2021.
- WasteType : jenis limbah + kode (Lampiran IX PP 22/2021) + batas lama simpan
- WasteLog  : logbook MASUK (dihasilkan & disimpan di TPS) dan KELUAR (diserahkan ke pengangkut berizin)
Neraca = total masuk - total keluar per jenis.

PENTING: batas lama simpan berbeda menurut jumlah limbah yang dihasilkan per hari & kategori bahayanya.
Isi `masa_simpan_hari` sesuai PP 22/2021 dan persetujuan lingkungan perusahaan Anda.
"""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel


class WasteType(BaseModel):
    KARAKTERISTIK = [
        ("MUDAH_MELEDAK", "Mudah meledak"), ("MUDAH_MENYALA", "Mudah menyala"), ("REAKTIF", "Reaktif"),
        ("INFEKSIUS", "Infeksius"), ("KOROSIF", "Korosif"), ("BERACUN", "Beracun"),
    ]

    kode = models.CharField(max_length=20, help_text="Kode limbah, mis. B105d")
    nama = models.CharField(max_length=150)
    kategori = models.CharField(max_length=20, blank=True, help_text="Kategori bahaya 1 / 2")
    karakteristik = models.CharField(max_length=20, choices=KARAKTERISTIK, blank=True)
    satuan = models.CharField(max_length=10, default="kg")
    masa_simpan_hari = models.PositiveIntegerField(default=90)
    aktif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Jenis Limbah B3"
        verbose_name_plural = "Jenis Limbah B3"
        ordering = ("kode",)

    def __str__(self):
        return f"{self.kode} - {self.nama}"


class WasteLog(BaseModel):
    ARAH = [("MASUK", "Masuk TPS (dihasilkan)"), ("KELUAR", "Keluar (diserahkan)")]

    jenis = models.ForeignKey(WasteType, on_delete=models.PROTECT, related_name="log")
    arah = models.CharField(max_length=6, choices=ARAH, db_index=True)
    tanggal = models.DateField(db_index=True)
    jumlah = models.DecimalField(max_digits=12, decimal_places=2)
    sumber = models.CharField("Sumber / asal limbah", max_length=150, blank=True)
    kemasan = models.CharField(max_length=100, blank=True, help_text="mis. drum 200 L, jumbo bag")
    tujuan = models.CharField("Pengangkut / pengolah berizin", max_length=200, blank=True)
    no_manifest = models.CharField("No. manifest / festronik", max_length=100, blank=True)
    catatan = models.TextField(blank=True)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                    blank=True, related_name="+")

    class Meta:
        verbose_name = "Logbook Limbah B3"
        verbose_name_plural = "Logbook Limbah B3"
        ordering = ("-tanggal", "-created_at")
