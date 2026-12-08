"""
Kepatuhan & sistem manajemen:
- CompanyProfile    : data perusahaan untuk kop dokumen & laporan P2K3 (1 baris saja)
- P2K3Meeting       : rapat Panitia Pembina K3 + notulen + keputusan
                      (dasar: Permenaker No. 13 Tahun 2025 tentang P2K3, menggantikan PER.04/MEN/1987)
- ControlledDocument: daftar induk dokumen SMK3 (kebijakan, prosedur, IK, formulir, izin, laporan)
                      dikelompokkan per 12 elemen audit SMK3 (PP No. 50 Tahun 2012)
"""
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModel, NumberedModel

ELEMEN_SMK3 = [
    (1, "Pembangunan dan pemeliharaan komitmen"),
    (2, "Pembuatan dan pendokumentasian rencana K3"),
    (3, "Pengendalian perancangan dan peninjauan kontrak"),
    (4, "Pengendalian dokumen"),
    (5, "Pembelian dan pengendalian produk"),
    (6, "Keamanan bekerja berdasarkan SMK3"),
    (7, "Standar pemantauan"),
    (8, "Pelaporan dan perbaikan kekurangan"),
    (9, "Pengelolaan material dan perpindahannya"),
    (10, "Pengumpulan dan penggunaan data"),
    (11, "Pemeriksaan SMK3"),
    (12, "Pengembangan keterampilan dan kemampuan"),
]


class CompanyProfile(BaseModel):
    nama = models.CharField(max_length=200, default="PT. Nama Perusahaan")
    logo = models.ImageField("Logo perusahaan (kop dokumen)", upload_to="logo/", null=True, blank=True)
    alamat = models.TextField(blank=True)
    telepon = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    nib = models.CharField("NIB", max_length=50, blank=True)
    kbli = models.CharField("KBLI / bidang usaha", max_length=150, blank=True)
    jumlah_tenaga_kerja_l = models.PositiveIntegerField("Tenaga kerja laki-laki", default=0)
    jumlah_tenaga_kerja_p = models.PositiveIntegerField("Tenaga kerja perempuan", default=0)
    no_bpjs_ketenagakerjaan = models.CharField("No. pendaftaran BPJS Ketenagakerjaan", max_length=50, blank=True)
    pimpinan = models.CharField("Nama pimpinan / direktur", max_length=150, blank=True)
    jabatan_pimpinan = models.CharField(max_length=100, default="Direktur")
    ahli_k3 = models.CharField("Ahli K3 / sekretaris P2K3", max_length=150, blank=True)
    no_sk_p2k3 = models.CharField("No. pengesahan P2K3", max_length=100, blank=True)
    tanggal_sk_p2k3 = models.DateField(null=True, blank=True)
    # [{nama, jabatan, unsur: PENGUSAHA/PEKERJA, posisi: KETUA/SEKRETARIS/ANGGOTA}]
    anggota_p2k3 = models.JSONField(default=list, blank=True)
    kebijakan_k3 = models.TextField("Teks kebijakan K3", blank=True)
    disnaker_tujuan = models.CharField("Dinas tenaga kerja tujuan laporan", max_length=200, blank=True,
                                       default="Kepala Dinas Tenaga Kerja Provinsi")

    class Meta:
        verbose_name = "Profil Perusahaan"
        verbose_name_plural = "Profil Perusahaan"

    @classmethod
    def get(cls):
        obj = cls.objects.order_by("created_at").first()
        return obj or cls.objects.create()

    @property
    def jumlah_tenaga_kerja(self):
        return self.jumlah_tenaga_kerja_l + self.jumlah_tenaga_kerja_p

    def __str__(self):
        return self.nama


class P2K3Meeting(NumberedModel):
    NUMBER_PREFIX = "P2K3"

    tanggal = models.DateTimeField(db_index=True)
    tempat = models.CharField(max_length=200)
    pimpinan_rapat = models.CharField(max_length=150)
    notulis = models.CharField(max_length=150, blank=True)
    # [{nama, jabatan, unsur}]
    peserta = models.JSONField(default=list, blank=True)
    agenda = models.TextField()
    pembahasan = models.TextField(blank=True)
    # [{uraian, pic (user id), tenggat, capa (id, diisi otomatis)}]
    keputusan = models.JSONField(default=list, blank=True)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                    blank=True, related_name="+")

    class Meta:
        verbose_name = "Rapat P2K3"
        verbose_name_plural = "Rapat P2K3"
        ordering = ("-tanggal",)

    def __str__(self):
        return f"{self.nomor} - {self.tanggal:%d-%m-%Y}"


class ControlledDocument(BaseModel):
    JENIS = [
        ("KEBIJAKAN", "Kebijakan"), ("PROSEDUR", "Prosedur (SOP)"), ("IK", "Instruksi kerja"),
        ("FORMULIR", "Formulir"), ("RENCANA", "Rencana / program K3"), ("IZIN", "Izin / sertifikat / riksa uji"),
        ("LAPORAN", "Laporan ke instansi"), ("REKAMAN", "Rekaman / bukti"), ("LAINNYA", "Lainnya"),
    ]

    kode = models.CharField(max_length=50, unique=True)
    judul = models.CharField(max_length=200)
    jenis = models.CharField(max_length=10, choices=JENIS)
    elemen = models.PositiveSmallIntegerField("Elemen SMK3", choices=ELEMEN_SMK3)
    revisi = models.PositiveSmallIntegerField(default=0)
    tanggal_berlaku = models.DateField(null=True, blank=True, help_text="Diisi bersamaan dengan unggah file yang sudah disahkan")
    tanggal_tinjau = models.DateField("Tinjau / perpanjang paling lambat", null=True, blank=True)
    pemilik = models.CharField("Pemilik dokumen / bagian", max_length=150, blank=True)
    distribusi = models.CharField("Distribusi / lokasi salinan terkendali", max_length=255, blank=True)
    dasar_hukum = models.CharField(max_length=200, blank=True)
    file = models.FileField(upload_to="dokumen-smk3/%Y/", null=True, blank=True)
    dicabut = models.BooleanField("Sudah tidak berlaku", default=False)
    bukti_cabut = models.FileField("Bukti pencabutan (memo / berita acara)", upload_to="dokumen-smk3/cabut/%Y/",
                                   max_length=255, null=True, blank=True)
    catatan = models.TextField(blank=True)

    class Meta:
        verbose_name = "Dokumen SMK3"
        verbose_name_plural = "Dokumen SMK3 (daftar induk)"
        ordering = ("elemen", "kode")

    @property
    def status(self):
        if self.dicabut:
            return "DICABUT"
        if not self.file:
            return "BELUM_ADA"  # terdaftar di daftar induk, file yang disahkan belum diunggah
        if not self.tanggal_tinjau:
            return "BERLAKU"
        today = timezone.localdate()
        if self.tanggal_tinjau < today:
            return "LEWAT_TINJAU"
        if self.tanggal_tinjau <= today + timedelta(days=30):
            return "SEGERA_TINJAU"
        return "BERLAKU"

    def __str__(self):
        return f"{self.kode} - {self.judul}"


class DocumentRevision(BaseModel):
    """
    Riwayat perubahan dokumen SMK3 (elemen 4 - pengendalian dokumen).
    Setiap baris = keadaan dokumen SETELAH perubahan, termasuk file versi saat itu.
    File versi lama tetap tersimpan, jadi bukti revisi sebelumnya tidak hilang.
    """

    JENIS = [
        ("TERBIT", "Diterbitkan"), ("REVISI", "Revisi"), ("PERPANJANGAN", "Perpanjangan / pembaruan"),
        ("FILE", "Penggantian file"), ("CABUT", "Dicabut / tidak berlaku"), ("AKTIF", "Diberlakukan kembali"),
        ("UBAH", "Perubahan data"),
    ]

    dokumen = models.ForeignKey(ControlledDocument, on_delete=models.CASCADE, related_name="riwayat")
    jenis = models.CharField(max_length=12, choices=JENIS)
    revisi = models.PositiveSmallIntegerField()
    tanggal_berlaku = models.DateField(null=True, blank=True)
    tanggal_tinjau = models.DateField(null=True, blank=True)
    file = models.FileField(max_length=255, blank=True)
    ringkasan = models.TextField("Ringkasan perubahan", blank=True)
    oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name="+")

    class Meta:
        verbose_name = "Riwayat dokumen SMK3"
        verbose_name_plural = "Riwayat dokumen SMK3"
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.dokumen.kode} rev.{self.revisi} {self.get_jenis_display()}"
