"""
Tabel INSPECTIONS + template checklist.

Format checklist_json (disimpan per inspeksi):
[
  {"item": "APAR tersedia & mudah dijangkau", "hasil": "SESUAI", "catatan": ""},
  {"item": "Tekanan APAR di zona hijau",     "hasil": "TIDAK_SESUAI", "catatan": "APAR B3 kosong"},
  {"item": "Label inspeksi bulanan",          "hasil": "NA", "catatan": ""}
]
hasil: SESUAI | TIDAK_SESUAI | NA
skor  = jumlah SESUAI / (SESUAI + TIDAK_SESUAI) x 100
"""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel, NumberedModel

TIPE_INSPEKSI = [
    ("APD", "Kepatuhan APD"),
    ("APAR", "APAR & Proteksi Kebakaran"),
    ("PERANCAH", "Perancah (Scaffolding)"),
    ("ALAT_BERAT", "Alat Berat / Forklift / Crane"),
    ("LISTRIK", "Instalasi Listrik"),
    ("HOUSEKEEPING", "Housekeeping / 5R"),
    ("MESIN", "Mesin & Peralatan Produksi"),
    ("P3K", "Kotak P3K"),
    ("UMUM", "Inspeksi Umum"),
]

HASIL_SESUAI = "SESUAI"
HASIL_TIDAK = "TIDAK_SESUAI"
HASIL_NA = "NA"


class ChecklistTemplate(BaseModel):
    nama = models.CharField(max_length=150)
    tipe = models.CharField(max_length=20, choices=TIPE_INSPEKSI)
    # list of {"item": "..."}
    items = models.JSONField(default=list)
    aktif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Template checklist"
        verbose_name_plural = "Template checklist"
        ordering = ("tipe", "nama")

    def __str__(self):
        return self.nama


class Inspection(NumberedModel):
    NUMBER_PREFIX = "INSP"

    inspektur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="inspeksi")
    template = models.ForeignKey(ChecklistTemplate, on_delete=models.SET_NULL, null=True, blank=True)
    incident = models.ForeignKey(
        "incidents.Incident", on_delete=models.SET_NULL, null=True, blank=True, related_name="inspeksi",
        help_text="Opsional: inspeksi lanjutan dari sebuah laporan insiden",
    )
    tipe = models.CharField(max_length=20, choices=TIPE_INSPEKSI, db_index=True)
    lokasi = models.CharField(max_length=200)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    tanggal = models.DateTimeField(db_index=True)
    checklist_json = models.JSONField(default=list)
    skor = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    jumlah_temuan = models.PositiveIntegerField(default=0)
    catatan = models.TextField(blank=True)
    buat_capa_otomatis = models.BooleanField(
        default=True, help_text="Buat CAPA otomatis untuk setiap item TIDAK_SESUAI"
    )

    class Meta:
        verbose_name = "Inspeksi"
        verbose_name_plural = "Inspeksi"
        ordering = ("-tanggal",)

    def hitung_skor(self):
        sesuai = sum(1 for i in self.checklist_json if i.get("hasil") == HASIL_SESUAI)
        tidak = sum(1 for i in self.checklist_json if i.get("hasil") == HASIL_TIDAK)
        self.jumlah_temuan = tidak
        self.skor = round(sesuai * 100 / (sesuai + tidak), 1) if (sesuai + tidak) else 0

    def save(self, *args, **kwargs):
        self.hitung_skor()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nomor} - {self.get_tipe_display()} @ {self.lokasi}"


class InspectionPhoto(BaseModel):
    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name="foto")
    file = models.ImageField(upload_to="inspeksi/%Y/%m/")
    item_index = models.IntegerField(null=True, blank=True, help_text="Index item checklist terkait")
    keterangan = models.CharField(max_length=200, blank=True)
