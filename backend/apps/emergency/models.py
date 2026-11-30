"""Emergency Response Engine (SOS) - tombol darurat dari HP atau alarm sensor IoT."""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel, NumberedModel


class SOSAlert(BaseModel):
    JENIS = [
        ("KECELAKAAN", "Kecelakaan / Korban"),
        ("KEBAKARAN", "Kebakaran"),
        ("GAS", "Kebocoran Gas / Bahan Kimia"),
        ("MEDIS", "Kondisi Medis"),
        ("EVAKUASI", "Perlu Evakuasi"),
        ("LAINNYA", "Lainnya"),
    ]
    SUMBER = [("MANUAL", "Tombol SOS"), ("IOT", "Sensor IoT")]
    STATUS = [("AKTIF", "Aktif"), ("DITANGANI", "Sedang Ditangani"), ("SELESAI", "Selesai"),
              ("FALSE_ALARM", "Alarm Palsu")]

    pelapor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name="sos")
    sumber = models.CharField(max_length=10, choices=SUMBER, default="MANUAL")
    device = models.ForeignKey("iot.Device", on_delete=models.SET_NULL, null=True, blank=True)
    jenis = models.CharField(max_length=15, choices=JENIS, default="LAINNYA")
    pesan = models.TextField(blank=True)
    lokasi = models.CharField(max_length=200, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    status = models.CharField(max_length=15, choices=STATUS, default="AKTIF", db_index=True)
    ditangani_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                       blank=True, related_name="+")
    ditangani_pada = models.DateTimeField(null=True, blank=True)
    selesai_pada = models.DateTimeField(null=True, blank=True)
    catatan_penanganan = models.TextField(blank=True)
    incident = models.ForeignKey("incidents.Incident", on_delete=models.SET_NULL, null=True, blank=True,
                                 help_text="Laporan insiden yang dibuat dari kejadian SOS ini")
    # eskalasi: berapa kali SOS ini sudah disiarkan ke tim & kapan terakhir
    jumlah_siaran = models.PositiveSmallIntegerField(default=0)
    terakhir_disiarkan = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Alarm SOS"
        verbose_name_plural = "Alarm SOS"
        ordering = ("-created_at",)

    @property
    def waktu_respon_detik(self):
        if self.ditangani_pada:
            return int((self.ditangani_pada - self.created_at).total_seconds())
        return None

    def __str__(self):
        return f"SOS {self.get_jenis_display()} - {self.created_at:%d/%m %H:%M}"


class EmergencyDrill(NumberedModel):
    """
    Latihan / simulasi tanggap darurat (evakuasi, kebakaran, tumpahan B3, P3K).
    Dasar: kesiapsiagaan tanggap darurat dalam SMK3 (PP 50/2012) dan unit penanggulangan kebakaran
    (Kepmenaker No. KEP.186/MEN/1999).
    """

    NUMBER_PREFIX = "DRL"
    JENIS = [
        ("KEBAKARAN", "Kebakaran"), ("EVAKUASI", "Evakuasi umum"), ("GEMPA", "Gempa bumi"),
        ("TUMPAHAN_B3", "Tumpahan / kebocoran B3"), ("P3K", "Pertolongan pertama / korban"),
        ("LAINNYA", "Lainnya"),
    ]
    HASIL = [("BAIK", "Baik"), ("CUKUP", "Cukup"), ("PERLU_PERBAIKAN", "Perlu perbaikan")]

    jenis = models.CharField(max_length=15, choices=JENIS)
    tanggal = models.DateField(db_index=True)
    lokasi = models.CharField(max_length=200)
    skenario = models.TextField()
    koordinator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name="+")
    jumlah_peserta = models.PositiveIntegerField(default=0)
    jam_alarm = models.TimeField("Jam alarm dibunyikan", null=True, blank=True)
    jam_berkumpul = models.TimeField("Jam semua orang di titik kumpul", null=True, blank=True)
    target_menit = models.PositiveSmallIntegerField("Target waktu evakuasi (menit)", default=5)
    pihak_luar = models.CharField("Pihak luar yang terlibat", max_length=200, blank=True,
                                  help_text="mis. Damkar, klinik, kawasan industri")
    hasil = models.CharField(max_length=20, choices=HASIL, default="BAIK")
    temuan = models.TextField("Temuan / kendala", blank=True)
    rekomendasi = models.TextField(blank=True)
    foto = models.ImageField(upload_to="drill/%Y/", null=True, blank=True)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name="+")

    class Meta:
        verbose_name = "Simulasi Tanggap Darurat"
        verbose_name_plural = "Simulasi Tanggap Darurat"
        ordering = ("-tanggal",)

    @property
    def durasi_evakuasi_menit(self):
        if not (self.jam_alarm and self.jam_berkumpul):
            return None
        a = self.jam_alarm.hour * 60 + self.jam_alarm.minute + self.jam_alarm.second / 60
        b = self.jam_berkumpul.hour * 60 + self.jam_berkumpul.minute + self.jam_berkumpul.second / 60
        return round(b - a, 1) if b >= a else None

    def __str__(self):
        return f"{self.nomor} - {self.get_jenis_display()}"
