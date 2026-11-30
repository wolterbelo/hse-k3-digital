"""Integrasi IoT - perangkat sensor (gas detector, suhu, kebisingan) dan data bacaannya."""
import secrets

from django.db import models

from apps.core.models import BaseModel


def generate_key():
    return secrets.token_hex(24)


class Device(BaseModel):
    device_id = models.CharField(max_length=64, unique=True, help_text="ID unik perangkat, mis. GAS-WWTP-01")
    nama = models.CharField(max_length=150)
    lokasi = models.CharField(max_length=200, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    api_key = models.CharField(max_length=64, default=generate_key, unique=True)
    aktif = models.BooleanField(default=True)
    terakhir_kirim = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Perangkat IoT"
        verbose_name_plural = "Perangkat IoT"
        ordering = ("nama",)

    def __str__(self):
        return f"{self.nama} ({self.device_id})"


class SensorReading(models.Model):
    STATUS = [("NORMAL", "Normal"), ("WARNING", "Peringatan"), ("ALARM", "Alarm")]

    id = models.BigAutoField(primary_key=True)  # data banyak -> pakai integer, bukan UUID
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="readings")
    parameter = models.CharField(max_length=20, db_index=True)  # H2S, CO, O2, LEL, SUHU, ...
    nilai = models.FloatField()
    satuan = models.CharField(max_length=10, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="NORMAL", db_index=True)
    waktu = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ("-waktu",)
        indexes = [models.Index(fields=["device", "parameter", "-waktu"])]
