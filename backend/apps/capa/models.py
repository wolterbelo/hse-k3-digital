"""
Tabel CORRECTIVE ACTIONS (CAPA) - tindakan perbaikan & pencegahan.
Sumber CAPA bisa dari: laporan insiden, temuan inspeksi, atau lainnya (audit, rapat P2K3).

Alur status: TERBUKA -> PROSES -> SELESAI -> TERVERIFIKASI
                                   \\-> (ditolak verifikator) -> PROSES
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import NumberedModel


class CorrectiveAction(NumberedModel):
    NUMBER_PREFIX = "CAPA"

    SUMBER = [("INSIDEN", "Laporan Insiden"), ("INSPEKSI", "Temuan Inspeksi"), ("LAINNYA", "Audit / Lainnya")]
    JENIS = [("KOREKTIF", "Korektif"), ("PREVENTIF", "Preventif")]
    STATUS = [
        ("TERBUKA", "Terbuka"),
        ("PROSES", "Dalam Proses"),
        ("SELESAI", "Selesai (menunggu verifikasi)"),
        ("TERVERIFIKASI", "Terverifikasi / Closed"),
    ]
    PRIORITAS = [("RENDAH", "Rendah"), ("SEDANG", "Sedang"), ("TINGGI", "Tinggi")]

    sumber_tipe = models.CharField(max_length=10, choices=SUMBER, default="LAINNYA")
    incident = models.ForeignKey("incidents.Incident", on_delete=models.CASCADE, null=True, blank=True,
                                 related_name="capa")
    inspection = models.ForeignKey("inspections.Inspection", on_delete=models.CASCADE, null=True, blank=True,
                                   related_name="capa")
    pic = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="capa_ditugaskan",
                            verbose_name="PIC")
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name="+")
    judul = models.CharField(max_length=200)
    tindakan = models.TextField()
    jenis = models.CharField(max_length=10, choices=JENIS, default="KOREKTIF")
    prioritas = models.CharField(max_length=10, choices=PRIORITAS, default="SEDANG")
    tenggat = models.DateField(db_index=True)
    status = models.CharField(max_length=15, choices=STATUS, default="TERBUKA", db_index=True)
    bukti = models.FileField("Bukti penyelesaian", upload_to="capa/%Y/%m/", null=True, blank=True)
    catatan_penyelesaian = models.TextField(blank=True)
    selesai_pada = models.DateTimeField(null=True, blank=True)
    diverifikasi_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                          blank=True, related_name="+")
    diverifikasi_pada = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "CAPA"
        verbose_name_plural = "CAPA"
        ordering = ("tenggat",)

    @property
    def sumber_id(self):
        return self.incident_id or self.inspection_id

    @property
    def terlambat(self):
        return self.status in ("TERBUKA", "PROSES") and self.tenggat < timezone.localdate()

    def __str__(self):
        return f"{self.nomor} - {self.judul}"
