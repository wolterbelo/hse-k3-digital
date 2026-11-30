"""Tabel USERS + Sertifikasi K3 (AK3 Umum, SIO, dll.)"""
import uuid
from datetime import timedelta

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModel
from apps.core.permissions import PEKERJA, ROLE_CHOICES


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=PEKERJA)
    nik_karyawan = models.CharField("NIK karyawan", max_length=30, blank=True)
    departemen = models.CharField(max_length=100, blank=True)
    jabatan = models.CharField(max_length=100, blank=True)
    no_hp = models.CharField("No. HP / WhatsApp", max_length=20, blank=True, help_text="Format 628xxxxxxxx")
    fcm_token = models.CharField("Token push mobile", max_length=255, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Pengguna"
        verbose_name_plural = "Pengguna"
        ordering = ("first_name", "username")

    @property
    def nama(self):
        return self.get_full_name() or self.username

    def __str__(self):
        return f"{self.nama} ({self.get_role_display()})"


class Sertifikasi(BaseModel):
    """Sertifikat kompetensi K3 milik pekerja, mis. AK3 Umum, SIO Operator Forklift."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sertifikasi")
    nama = models.CharField(max_length=150)
    nomor = models.CharField(max_length=100, blank=True)
    penerbit = models.CharField(max_length=150, blank=True)
    berlaku_sampai = models.DateField(null=True, blank=True)
    file = models.FileField(upload_to="sertifikasi/%Y/%m/", null=True, blank=True)

    class Meta:
        verbose_name = "Sertifikasi"
        verbose_name_plural = "Sertifikasi"
        ordering = ("berlaku_sampai",)

    @property
    def status(self):
        if not self.berlaku_sampai:
            return "SEUMUR_HIDUP"
        today = timezone.localdate()
        if self.berlaku_sampai < today:
            return "KADALUARSA"
        if self.berlaku_sampai <= today + timedelta(days=60):
            return "SEGERA_KADALUARSA"
        return "AKTIF"

    def __str__(self):
        return f"{self.nama} - {self.user.nama}"
