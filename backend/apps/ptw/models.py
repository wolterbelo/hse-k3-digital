"""
Tabel PTW (Permit to Work / Izin Kerja Berbahaya) + riwayat approval berjenjang.

Alur status:
  DRAFT -> DIAJUKAN -> DISETUJUI_PENGAWAS -> AKTIF -> SELESAI
                  \\-> DITOLAK         \\-> DITOLAK
  (pemohon dapat DIBATALKAN selama belum AKTIF)
"""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel, NumberedModel


class PermitToWork(NumberedModel):
    NUMBER_PREFIX = "PTW"

    JENIS = [
        ("PANAS", "Pekerjaan Panas (Hot Work: las, gerinda, potong)"),
        ("KETINGGIAN", "Bekerja di Ketinggian"),
        ("RUANG_TERBATAS", "Ruang Terbatas (Confined Space)"),
        ("LISTRIK", "Pekerjaan Listrik / LOTO"),
        ("PENGGALIAN", "Penggalian"),
        ("ANGKAT_BERAT", "Pengangkatan Berat (Lifting)"),
        ("BAHAN_KIMIA", "Bahan Kimia Berbahaya"),
        ("UMUM", "Pekerjaan Umum"),
    ]
    STATUS = [
        ("DRAFT", "Draft"),
        ("DIAJUKAN", "Diajukan"),
        ("DISETUJUI_PENGAWAS", "Disetujui Pengawas"),
        ("AKTIF", "Aktif (Disetujui HSE)"),
        ("SELESAI", "Selesai / Ditutup"),
        ("DITOLAK", "Ditolak"),
        ("DIBATALKAN", "Dibatalkan"),
    ]

    pemohon = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="ptw_diajukan")
    jenis_pekerjaan = models.CharField(max_length=20, choices=JENIS, db_index=True)
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True)
    lokasi = models.CharField(max_length=200)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    mulai = models.DateTimeField()
    selesai = models.DateTimeField()
    jumlah_pekerja = models.PositiveIntegerField(default=1)
    kontraktor = models.CharField(max_length=150, blank=True)
    # daftar bahaya, pengendalian & APD dalam bentuk list JSON, mis. ["Helm", "Body harness"]
    bahaya = models.JSONField(default=list, blank=True)
    pengendalian = models.JSONField(default=list, blank=True)
    apd = models.JSONField("APD wajib", default=list, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="DIAJUKAN", db_index=True)
    ditutup_pada = models.DateTimeField(null=True, blank=True)
    catatan_penutupan = models.TextField(blank=True)
    bukti_penutupan = models.FileField("Bukti penutupan (scan PTW bertanda tangan)", upload_to="ptw/penutupan/%Y/",
                                       max_length=255, null=True, blank=True)

    class Meta:
        verbose_name = "Permit to Work"
        verbose_name_plural = "Permit to Work"
        ordering = ("-mulai",)

    def __str__(self):
        return f"{self.nomor} - {self.judul}"

    @property
    def approval_terakhir(self):
        return self.approvals.order_by("-created_at").first()


class PTWApproval(BaseModel):
    TAHAP = [("PENGAWAS", "Pengawas"), ("HSE", "HSE Officer")]
    KEPUTUSAN = [("DISETUJUI", "Disetujui"), ("DITOLAK", "Ditolak")]

    ptw = models.ForeignKey(PermitToWork, on_delete=models.CASCADE, related_name="approvals")
    tahap = models.CharField(max_length=10, choices=TAHAP)
    approver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    keputusan = models.CharField(max_length=10, choices=KEPUTUSAN)
    catatan = models.TextField(blank=True)

    class Meta:
        ordering = ("created_at",)
        verbose_name = "Approval PTW"
        verbose_name_plural = "Approval PTW"
