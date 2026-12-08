from rest_framework import serializers

from . import pelaporan as lapor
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
    pelaporan = serializers.SerializerMethodField()

    def get_pelaporan(self, obj):
        """Status kewajiban lapor Disnaker / BPJS (batas 2x24 jam) beserta tautan bukti."""
        r = lapor.ringkasan(obj)
        req = self.context.get("request")
        for x in r["langkah"]:
            berkas = getattr(obj, lapor.LANGKAH[x["kunci"]][2])
            x["bukti"] = (req.build_absolute_uri(berkas.url) if req else berkas.url) if berkas else None
        return r

    class Meta:
        model = Incident
        fields = (
            "id", "nomor", "pelapor", "pelapor_nama", "kategori", "kategori_display",
            "tingkat_keparahan", "judul", "deskripsi", "lokasi", "latitude", "longitude",
            "waktu_kejadian", "status", "status_display", "nama_korban", "hari_hilang",
            "diverifikasi_oleh", "diverifikasi_oleh_nama", "diverifikasi_pada",
            "catatan_verifikasi", "akar_masalah", "bukti_penutupan", "pelaporan", "foto", "log", "created_at", "updated_at",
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


class PelaporanSerializer(serializers.Serializer):
    """POST /incidents/{id}/pelaporan/ - catat satu langkah pelaporan (file bukti wajib)."""
    langkah = serializers.ChoiceField(choices=list(lapor.LANGKAH))
    waktu = serializers.DateTimeField(required=False)
    kondisi_akhir = serializers.ChoiceField(choices=[c[0] for c in Incident.KONDISI_AKHIR], required=False)
    catatan = serializers.CharField(required=False, allow_blank=True)


class AturPelaporanSerializer(serializers.Serializer):
    """POST /incidents/{id}/atur-pelaporan/ - pengecualian wajib lapor / klaim, dan daftar periksa klaim."""
    wajib_lapor = serializers.BooleanField(required=False, allow_null=True)
    klaim_bpjs = serializers.BooleanField(required=False, allow_null=True)
    alasan = serializers.CharField(required=False, allow_blank=True)
    kelengkapan = serializers.DictField(child=serializers.BooleanField(), required=False)
