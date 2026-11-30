from rest_framework import serializers

from .models import Incident, IncidentLog, IncidentPhoto


class IncidentPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = IncidentPhoto
        fields = ("id", "file", "keterangan", "created_at")


class IncidentLogSerializer(serializers.ModelSerializer):
    oleh_nama = serializers.CharField(source="oleh.nama", read_only=True, default="")

    class Meta:
        model = IncidentLog
        fields = ("id", "oleh_nama", "dari_status", "ke_status", "catatan", "created_at")


class IncidentSerializer(serializers.ModelSerializer):
    """`id` boleh dikirim oleh aplikasi mobile (UUID buatan HP) untuk mendukung offline-first."""

    pelapor_nama = serializers.CharField(source="pelapor.nama", read_only=True)
    kategori_display = serializers.CharField(source="get_kategori_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    diverifikasi_oleh_nama = serializers.CharField(source="diverifikasi_oleh.nama", read_only=True, default=None)
    foto = IncidentPhotoSerializer(many=True, read_only=True)
    log = IncidentLogSerializer(many=True, read_only=True)

    class Meta:
        model = Incident
        fields = (
            "id", "nomor", "pelapor", "pelapor_nama", "kategori", "kategori_display",
            "tingkat_keparahan", "judul", "deskripsi", "lokasi", "latitude", "longitude",
            "waktu_kejadian", "status", "status_display", "nama_korban", "hari_hilang",
            "diverifikasi_oleh", "diverifikasi_oleh_nama", "diverifikasi_pada",
            "catatan_verifikasi", "akar_masalah", "bukti_penutupan", "foto", "log", "created_at", "updated_at",
        )
        read_only_fields = (
            "nomor", "pelapor", "status", "diverifikasi_oleh", "diverifikasi_pada", "catatan_verifikasi",
            "bukti_penutupan",
        )


class IncidentVerifySerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["DIVERIFIKASI", "INVESTIGASI", "SELESAI", "DITOLAK"])
    catatan = serializers.CharField(required=False, allow_blank=True)
    tingkat_keparahan = serializers.ChoiceField(choices=[c[0] for c in Incident.KEPARAHAN], required=False)
    kategori = serializers.ChoiceField(choices=[c[0] for c in Incident.KATEGORI], required=False)
    hari_hilang = serializers.IntegerField(required=False, min_value=0)
    akar_masalah = serializers.CharField(required=False, allow_blank=True)
