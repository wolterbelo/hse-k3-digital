"""
Kesehatan kerja:
- Pemeriksaan kesehatan tenaga kerja (MCU): sebelum bekerja, berkala, khusus
  (dasar: Permenakertrans No. PER.02/MEN/1980).
  PRIVASI: aplikasi hanya menyimpan KESIMPULAN kelaikan kerja & rekomendasi pembatasan kerja.
  Hasil medis lengkap disimpan sebagai lampiran yang hanya bisa dibuka HSE Officer / Admin / pekerja ybs.
- Pengukuran lingkungan kerja (faktor fisika, kimia, dll.) dibandingkan Nilai Ambang Batas
  (dasar: Permenaker No. 5 Tahun 2018 tentang K3 Lingkungan Kerja).
"""
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModel, NumberedModel


class MedicalCheckup(BaseModel):
    JENIS = [
        ("AWAL", "Sebelum bekerja"),
        ("BERKALA", "Berkala"),
        ("KHUSUS", "Khusus"),
        ("LAINNYA", "Lainnya"),
    ]
    KELAIKAN = [
        ("FIT", "Laik kerja"),
        ("FIT_CATATAN", "Laik kerja dengan catatan"),
        ("UNFIT_SEMENTARA", "Tidak laik sementara"),
        ("UNFIT", "Tidak laik"),
    ]

    pekerja = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mcu")
    jenis = models.CharField(max_length=10, choices=JENIS, default="BERKALA")
    tanggal = models.DateField(db_index=True)
    pemeriksa = models.CharField("Klinik / dokter pemeriksa", max_length=150, blank=True)
    kelaikan = models.CharField(max_length=20, choices=KELAIKAN, default="FIT")
    rekomendasi = models.TextField("Rekomendasi / pembatasan kerja", blank=True,
                                   help_text="Contoh: tidak bekerja di ketinggian. JANGAN tulis diagnosis di sini.")
    berlaku_sampai = models.DateField("Pemeriksaan berikutnya", null=True, blank=True, db_index=True)
    lampiran = models.FileField("Hasil MCU (rahasia)", upload_to="mcu/%Y/", null=True, blank=True)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                    blank=True, related_name="+")

    class Meta:
        verbose_name = "Pemeriksaan Kesehatan (MCU)"
        verbose_name_plural = "Pemeriksaan Kesehatan (MCU)"
        ordering = ("-tanggal",)

    @property
    def status_jadwal(self):
        if not self.berlaku_sampai:
            return "-"
        today = timezone.localdate()
        if self.berlaku_sampai < today:
            return "TERLEWAT"
        if self.berlaku_sampai <= today + timedelta(days=30):
            return "SEGERA"
        return "TERJADWAL"


class WorkEnvMeasurement(NumberedModel):
    NUMBER_PREFIX = "LK"
    FAKTOR = [
        ("FISIKA", "Fisika (kebisingan, getaran, iklim kerja, radiasi)"),
        ("KIMIA", "Kimia (gas, uap, debu, asap)"),
        ("BIOLOGI", "Biologi"),
        ("ERGONOMI", "Ergonomi"),
        ("PSIKOLOGI", "Psikologi"),
        ("PENCAHAYAAN", "Pencahayaan"),
        ("HIGIENE", "Higiene & sanitasi"),
    ]
    ARAH = [("MAKS", "Tidak boleh melebihi"), ("MIN", "Tidak boleh kurang dari")]

    tanggal = models.DateField(db_index=True)
    lokasi = models.CharField(max_length=200)
    faktor = models.CharField(max_length=15, choices=FAKTOR)
    parameter = models.CharField(max_length=100, help_text="mis. Kebisingan 8 jam, Debu total, Pencahayaan meja kerja")
    nilai = models.DecimalField(max_digits=12, decimal_places=3)
    satuan = models.CharField(max_length=20)
    nab = models.DecimalField("Nilai ambang batas / standar", max_digits=12, decimal_places=3)
    arah = models.CharField(max_length=4, choices=ARAH, default="MAKS")
    pelaksana = models.CharField("Pelaksana pengukuran", max_length=150, blank=True,
                                 help_text="Internal atau PJK3 / laboratorium")
    no_laporan = models.CharField(max_length=100, blank=True)
    tindak_lanjut = models.TextField(blank=True)
    lampiran = models.FileField(upload_to="lingkungan-kerja/%Y/", null=True, blank=True)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                    blank=True, related_name="+")

    class Meta:
        verbose_name = "Pengukuran Lingkungan Kerja"
        verbose_name_plural = "Pengukuran Lingkungan Kerja"
        ordering = ("-tanggal",)

    @property
    def memenuhi(self):
        return self.nilai <= self.nab if self.arah == "MAKS" else self.nilai >= self.nab
