"""Tabel INCIDENTS - pelaporan bahaya, near miss, kecelakaan kerja."""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel, NumberedModel


class Incident(NumberedModel):
    NUMBER_PREFIX = "INS"

    KATEGORI = [
        ("UNSAFE_ACT", "Tindakan Tidak Aman"),
        ("UNSAFE_CONDITION", "Kondisi Tidak Aman"),
        ("NEAR_MISS", "Nyaris Celaka (Near Miss)"),
        ("FIRST_AID", "Pertolongan Pertama (First Aid)"),
        ("MEDICAL", "Perawatan Medis (Medical Treatment)"),
        ("LTI", "Kecelakaan Hilang Hari Kerja (LTI)"),
        ("FATALITY", "Fatal"),
        ("PROPERTY_DAMAGE", "Kerusakan Aset"),
        ("ENVIRONMENT", "Pencemaran Lingkungan"),
        ("FIRE", "Kebakaran"),
    ]
    KEPARAHAN = [("RENDAH", "Rendah"), ("SEDANG", "Sedang"), ("TINGGI", "Tinggi"), ("KRITIS", "Kritis")]
    STATUS = [
        ("DILAPORKAN", "Dilaporkan"),
        ("DIVERIFIKASI", "Diverifikasi"),
        ("INVESTIGASI", "Dalam Investigasi"),
        ("SELESAI", "Selesai / Ditutup"),
        ("DITOLAK", "Ditolak / Tidak Valid"),
    ]
    # Kategori yang dihitung sebagai kecelakaan dengan korban (untuk statistik)
    KATEGORI_CEDERA = {"FIRST_AID", "MEDICAL", "LTI", "FATALITY"}

    pelapor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="laporan_insiden")
    kategori = models.CharField(max_length=20, choices=KATEGORI, db_index=True)
    tingkat_keparahan = models.CharField(max_length=10, choices=KEPARAHAN, default="RENDAH")
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField()
    lokasi = models.CharField(max_length=200, blank=True, help_text="Nama area, mis. Gudang B / Lantai 2")
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    waktu_kejadian = models.DateTimeField(db_index=True)
    status = models.CharField(max_length=15, choices=STATUS, default="DILAPORKAN", db_index=True)

    # diisi bila ada korban
    nama_korban = models.CharField(max_length=150, blank=True)
    hari_hilang = models.PositiveIntegerField("Hari kerja hilang", default=0)

    # verifikasi oleh HSE
    diverifikasi_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    diverifikasi_pada = models.DateTimeField(null=True, blank=True)
    catatan_verifikasi = models.TextField(blank=True)
    akar_masalah = models.TextField("Akar masalah (root cause)", blank=True)
    bukti_penutupan = models.FileField("Bukti penutupan (laporan investigasi / berita acara)",
                                       upload_to="insiden/penutupan/%Y/", max_length=255, null=True, blank=True)

    # ---- Pelaporan ke instansi (Permenaker 03/MEN/1998; Permenaker 5/2021 jo. 1/2025) ----
    # Wajib lapor & klaim BPJS mengikuti kategori; HSE boleh menimpa dengan alasan tertulis.
    wajib_lapor_atur = models.BooleanField("Wajib lapor Disnaker (diatur HSE)", null=True, blank=True)
    klaim_bpjs_atur = models.BooleanField("Perlu laporan BPJS / klaim JKK (diatur HSE)", null=True, blank=True)
    alasan_pengaturan_lapor = models.TextField(blank=True)
    lapor_disnaker_pada = models.DateTimeField("Dilaporkan ke Disnaker", null=True, blank=True)
    bukti_lapor_disnaker = models.FileField(upload_to="insiden/pelaporan/%Y/", max_length=255, null=True, blank=True)
    bpjs_tahap1_pada = models.DateTimeField("Laporan BPJS Tahap I (Formulir 3 KK1)", null=True, blank=True)
    bukti_bpjs_tahap1 = models.FileField(upload_to="insiden/pelaporan/%Y/", max_length=255, null=True, blank=True)
    surat_dokter_pada = models.DateTimeField("Surat keterangan dokter terbit", null=True, blank=True)
    bukti_surat_dokter = models.FileField(upload_to="insiden/pelaporan/%Y/", max_length=255, null=True, blank=True)
    KONDISI_AKHIR = [("SEMBUH", "Sembuh / STMB berakhir"), ("CACAT_SEBAGIAN", "Cacat sebagian"),
                     ("CACAT_TOTAL", "Cacat total tetap"), ("MENINGGAL", "Meninggal dunia")]
    kondisi_akhir = models.CharField(max_length=20, choices=KONDISI_AKHIR, blank=True)
    bpjs_tahap2_pada = models.DateTimeField("Laporan BPJS Tahap II", null=True, blank=True)
    bukti_bpjs_tahap2 = models.FileField(upload_to="insiden/pelaporan/%Y/", max_length=255, null=True, blank=True)
    kelengkapan_klaim = models.JSONField("Daftar periksa dokumen klaim", default=dict, blank=True)
    pengingat_lapor = models.JSONField(default=list, blank=True, help_text="Tahap pengingat yang sudah dikirim")

    class Meta:
        verbose_name = "Insiden / Laporan Bahaya"
        verbose_name_plural = "Insiden / Laporan Bahaya"
        ordering = ("-waktu_kejadian",)

    def __str__(self):
        return f"{self.nomor} - {self.judul}"


class IncidentPhoto(BaseModel):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="foto")
    file = models.ImageField(upload_to="insiden/%Y/%m/")
    keterangan = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Foto insiden"
        verbose_name_plural = "Foto insiden"
        ordering = ("created_at",)


class IncidentLog(BaseModel):
    """Jejak audit setiap perubahan status laporan."""

    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="log")
    oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    dari_status = models.CharField(max_length=15, blank=True)
    ke_status = models.CharField(max_length=15)
    catatan = models.TextField(blank=True)

    class Meta:
        ordering = ("created_at",)
