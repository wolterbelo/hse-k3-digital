"""
Pengembangan kompetensi K3 (PP 50/2012 elemen 12 - pengembangan keterampilan & kemampuan):
- Pelatihan / Safety Induction / sosialisasi + daftar peserta & nilai
- Toolbox Meeting (safety talk sebelum kerja) + daftar hadir

Peserta bisa karyawan (user) atau tamu / kontraktor (cukup nama & perusahaan).
"""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel, NumberedModel


class Training(NumberedModel):
    NUMBER_PREFIX = "TRN"
    JENIS = [
        ("SAFETY_INDUCTION", "Safety Induction (karyawan baru / tamu / kontraktor)"),
        ("PELATIHAN_K3", "Pelatihan K3 internal"),
        ("SERTIFIKASI", "Pelatihan sertifikasi eksternal (AK3, SIO, P3K, dll.)"),
        ("SOSIALISASI", "Sosialisasi prosedur / kebijakan"),
        ("LAINNYA", "Lainnya"),
    ]

    jenis = models.CharField(max_length=20, choices=JENIS, db_index=True)
    judul = models.CharField(max_length=200)
    tanggal = models.DateField(db_index=True)
    durasi_jam = models.DecimalField(max_digits=5, decimal_places=1, default=1)
    instruktur = models.CharField(max_length=150, blank=True)
    lembaga = models.CharField("Lembaga / PJK3 penyelenggara", max_length=150, blank=True)
    lokasi = models.CharField(max_length=200, blank=True)
    materi = models.TextField(blank=True)
    nilai_lulus = models.PositiveSmallIntegerField(default=70)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                    blank=True, related_name="+")

    class Meta:
        verbose_name = "Pelatihan / Induction"
        verbose_name_plural = "Pelatihan / Induction"
        ordering = ("-tanggal",)

    def __str__(self):
        return f"{self.nomor} - {self.judul}"


class TrainingParticipant(BaseModel):
    training = models.ForeignKey(Training, on_delete=models.CASCADE, related_name="peserta")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name="pelatihan")
    nama = models.CharField(max_length=150, blank=True, help_text="Diisi untuk tamu / kontraktor")
    perusahaan = models.CharField(max_length=150, blank=True)
    hadir = models.BooleanField(default=True)
    nilai_pre = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    nilai_post = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)

    class Meta:
        ordering = ("created_at",)

    @property
    def nama_tampil(self):
        return self.user.nama if self.user_id else self.nama

    @property
    def lulus(self):
        if self.nilai_post is None:
            return None
        return self.nilai_post >= self.training.nilai_lulus


class ToolboxMeeting(NumberedModel):
    NUMBER_PREFIX = "TBM"

    waktu = models.DateTimeField(db_index=True)
    lokasi = models.CharField(max_length=200)
    topik = models.CharField(max_length=200)
    materi = models.TextField("Ringkasan materi / pesan keselamatan", blank=True)
    bahaya_hari_ini = models.TextField("Bahaya pekerjaan hari ini", blank=True)
    pemimpin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="toolbox_dipimpin")
    durasi_menit = models.PositiveSmallIntegerField(default=10)
    foto = models.ImageField(upload_to="toolbox/%Y/%m/", null=True, blank=True)

    class Meta:
        verbose_name = "Toolbox Meeting"
        verbose_name_plural = "Toolbox Meeting"
        ordering = ("-waktu",)

    def __str__(self):
        return f"{self.nomor} - {self.topik}"


class ToolboxAttendance(BaseModel):
    CARA = [("MANUAL", "Dicatat pemimpin"), ("HP", "Konfirmasi dari HP")]

    meeting = models.ForeignKey(ToolboxMeeting, on_delete=models.CASCADE, related_name="peserta")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name="toolbox_hadir")
    nama = models.CharField(max_length=150, blank=True)
    perusahaan = models.CharField(max_length=150, blank=True)
    cara = models.CharField(max_length=10, choices=CARA, default="MANUAL")

    class Meta:
        ordering = ("created_at",)
        constraints = [
            models.UniqueConstraint(fields=["meeting", "user"], condition=models.Q(user__isnull=False),
                                    name="toolbox_satu_user_sekali"),
        ]

    @property
    def nama_tampil(self):
        return self.user.nama if self.user_id else self.nama
