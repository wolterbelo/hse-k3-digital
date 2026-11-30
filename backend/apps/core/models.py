"""
Model dasar yang dipakai semua tabel.

- id memakai UUID agar aplikasi mobile bisa membuat ID sendiri saat OFFLINE,
  lalu dikirim ke server saat sinyal kembali (tidak ada bentrok ID).
- created_at / updated_at dipakai untuk audit dan sinkronisasi (pull data terbaru).
"""
import uuid

from django.db import models
from django.utils import timezone


class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        abstract = True
        ordering = ("-created_at",)


class NumberedModel(BaseModel):
    """
    Menambahkan nomor dokumen yang mudah dibaca manusia, contoh: INS-2026-0007.
    Subclass wajib mengisi NUMBER_PREFIX.
    """

    NUMBER_PREFIX = "DOC"
    nomor = models.CharField(max_length=30, unique=True, blank=True, editable=False)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.nomor:
            self.nomor = self._generate_nomor()
        super().save(*args, **kwargs)

    @classmethod
    def _generate_nomor(cls):
        year = timezone.localdate().year
        prefix = f"{cls.NUMBER_PREFIX}-{year}-"
        last = (
            cls.objects.filter(nomor__startswith=prefix)
            .order_by("-nomor")
            .values_list("nomor", flat=True)
            .first()
        )
        seq = int(last.rsplit("-", 1)[1]) + 1 if last else 1
        return f"{prefix}{seq:04d}"
