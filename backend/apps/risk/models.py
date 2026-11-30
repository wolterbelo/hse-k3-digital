"""
Manajemen risiko:
- HIRADC (Hazard Identification, Risk Assessment and Determining Control) / IBPR
  dasar: PP 50/2012 lampiran I (perencanaan K3 berdasarkan identifikasi bahaya & penilaian risiko)
- JSA (Job Safety Analysis) - analisis bahaya per langkah pekerjaan.

Matriks risiko 5 x 5 (Peluang x Keparahan). Batas tingkat risiko bisa diubah di RISK_LEVELS.
"""
from django.conf import settings
from django.db import models

from apps.core.models import NumberedModel

# skor = peluang (1-5) x keparahan (1-5)
RISK_LEVELS = [  # (skor maksimum, kode, label)
    (4, "RENDAH", "Rendah"),
    (9, "SEDANG", "Sedang"),
    (16, "TINGGI", "Tinggi"),
    (25, "EKSTREM", "Ekstrem"),
]
PELUANG = {1: "Hampir tidak mungkin", 2: "Jarang", 3: "Mungkin", 4: "Sering", 5: "Hampir pasti"}
KEPARAHAN = {1: "Tidak signifikan", 2: "Ringan (P3K)", 3: "Sedang (perawatan medis)",
             4: "Berat (hilang hari kerja / cacat)", 5: "Fatal / bencana"}
HIERARKI = ["Eliminasi", "Substitusi", "Rekayasa teknik", "Administrasi", "APD"]


def risk_level(peluang, keparahan):
    try:
        skor = int(peluang) * int(keparahan)
    except (TypeError, ValueError):
        return 0, ""
    for batas, kode, _ in RISK_LEVELS:
        if skor <= batas:
            return skor, kode
    return skor, "EKSTREM"


class Hiradc(NumberedModel):
    NUMBER_PREFIX = "HIRA"
    STATUS = [("DRAFT", "Draft"), ("DISETUJUI", "Disetujui")]

    judul = models.CharField(max_length=200, help_text="mis. HIRADC Area Produksi CNC")
    departemen = models.CharField(max_length=100, blank=True)
    area = models.CharField(max_length=200, blank=True)
    tanggal = models.DateField()
    tanggal_tinjau = models.DateField("Tinjau ulang berikutnya", null=True, blank=True)
    revisi = models.PositiveSmallIntegerField(default=0)
    # items: [{kegiatan, kondisi (R/NR/D), bahaya, risiko, peluang, keparahan, pengendalian,
    #          rekomendasi, hierarki, peluang_sisa, keparahan_sisa, pic, regulasi}]
    items = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="DRAFT", db_index=True)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                    blank=True, related_name="+")
    disetujui_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                       blank=True, related_name="+")
    disetujui_pada = models.DateTimeField(null=True, blank=True)
    bukti_persetujuan = models.FileField("Scan lembar bertanda tangan", upload_to="risiko/persetujuan/%Y/",
                                         max_length=255, null=True, blank=True)

    class Meta:
        verbose_name = "HIRADC"
        verbose_name_plural = "HIRADC"
        ordering = ("-tanggal",)

    def hitung(self):
        """Isi skor & tingkat risiko awal dan sisa untuk setiap baris."""
        for it in self.items:
            it["skor"], it["tingkat"] = risk_level(it.get("peluang"), it.get("keparahan"))
            it["skor_sisa"], it["tingkat_sisa"] = risk_level(it.get("peluang_sisa"), it.get("keparahan_sisa"))

    @property
    def ringkasan(self):
        hasil = {kode: 0 for _, kode, _ in RISK_LEVELS}
        for it in self.items:
            if it.get("tingkat") in hasil:
                hasil[it["tingkat"]] += 1
        return hasil

    def save(self, *args, **kwargs):
        self.hitung()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nomor} - {self.judul}"


class Jsa(NumberedModel):
    NUMBER_PREFIX = "JSA"
    STATUS = [("DRAFT", "Draft"), ("DISETUJUI", "Disetujui")]

    pekerjaan = models.CharField(max_length=200)
    lokasi = models.CharField(max_length=200, blank=True)
    departemen = models.CharField(max_length=100, blank=True)
    tanggal = models.DateField()
    ptw = models.ForeignKey("ptw.PermitToWork", on_delete=models.SET_NULL, null=True, blank=True,
                            related_name="jsa", verbose_name="PTW terkait")
    apd = models.JSONField("APD wajib", default=list, blank=True)
    peralatan = models.TextField("Peralatan yang digunakan", blank=True)
    # langkah: [{langkah, bahaya, pengendalian, pic}]
    langkah = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="DRAFT", db_index=True)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                    blank=True, related_name="+")
    disetujui_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                       blank=True, related_name="+")
    disetujui_pada = models.DateTimeField(null=True, blank=True)
    bukti_persetujuan = models.FileField("Scan lembar bertanda tangan", upload_to="risiko/persetujuan/%Y/",
                                         max_length=255, null=True, blank=True)

    class Meta:
        verbose_name = "JSA"
        verbose_name_plural = "JSA"
        ordering = ("-tanggal",)

    def __str__(self):
        return f"{self.nomor} - {self.pekerjaan}"
