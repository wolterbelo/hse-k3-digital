"""Jam kerja orang (man-hours) per bulan - dasar perhitungan LTIFR & Severity Rate."""
from django.db import models

from apps.core.models import BaseModel


class ManHours(BaseModel):
    periode = models.DateField(unique=True, help_text="Isi tanggal 1 bulan tsb, mis. 2026-10-01")
    jumlah_pekerja = models.PositiveIntegerField(default=0)
    total_jam = models.PositiveIntegerField("Total jam kerja orang", default=0)
    catatan = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Jam kerja (man-hours)"
        verbose_name_plural = "Jam kerja (man-hours)"
        ordering = ("-periode",)

    def __str__(self):
        return f"{self.periode:%b %Y}: {self.total_jam} jam"
