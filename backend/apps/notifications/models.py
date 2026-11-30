"""Log semua notifikasi yang dikirim (in-app, WhatsApp, email, push) - untuk audit."""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel


class Notification(BaseModel):
    KANAL = [
        ("IN_APP", "Dalam aplikasi"),
        ("CONSOLE", "Console (dev)"),
        ("EMAIL", "Email"),
        ("WHATSAPP", "WhatsApp"),
        ("PUSH", "Push mobile"),
    ]
    PRIORITAS = [("NORMAL", "Normal"), ("TINGGI", "Tinggi"), ("DARURAT", "Darurat")]
    STATUS = [("TERKIRIM", "Terkirim"), ("GAGAL", "Gagal"), ("DILEWATI", "Dilewati")]

    penerima = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifikasi")
    kanal = models.CharField(max_length=10, choices=KANAL, default="IN_APP")
    judul = models.CharField(max_length=200)
    pesan = models.TextField()
    prioritas = models.CharField(max_length=10, choices=PRIORITAS, default="NORMAL")
    status = models.CharField(max_length=10, choices=STATUS, default="TERKIRIM")
    error = models.TextField(blank=True)
    dibaca = models.BooleanField(default=False)
    # referensi ke data terkait, mis. ("incident", "<uuid>")
    terkait_tipe = models.CharField(max_length=30, blank=True)
    terkait_id = models.CharField(max_length=64, blank=True)

    class Meta:
        verbose_name = "Notifikasi"
        verbose_name_plural = "Notifikasi"
        ordering = ("-created_at",)

    def __str__(self):
        return f"[{self.kanal}] {self.judul} -> {self.penerima}"
