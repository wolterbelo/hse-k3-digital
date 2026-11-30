from rest_framework import serializers

from .models import CorrectiveAction


class CorrectiveActionSerializer(serializers.ModelSerializer):
    pic_nama = serializers.CharField(source="pic.nama", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    sumber_id = serializers.UUIDField(read_only=True)
    sumber_nomor = serializers.SerializerMethodField()
    terlambat = serializers.BooleanField(read_only=True)

    class Meta:
        model = CorrectiveAction
        fields = (
            "id", "nomor", "sumber_tipe", "sumber_id", "sumber_nomor", "incident", "inspection",
            "pic", "pic_nama", "judul", "tindakan", "jenis", "prioritas", "tenggat", "status",
            "status_display", "terlambat", "bukti", "catatan_penyelesaian", "selesai_pada",
            "diverifikasi_oleh", "diverifikasi_pada", "created_at", "updated_at",
        )
        read_only_fields = ("nomor", "status", "selesai_pada", "diverifikasi_oleh", "diverifikasi_pada")

    def get_sumber_nomor(self, obj):
        src = obj.incident or obj.inspection
        return src.nomor if src else None

    def validate(self, attrs):
        tipe = attrs.get("sumber_tipe", getattr(self.instance, "sumber_tipe", "LAINNYA"))
        if tipe == "INSIDEN" and not attrs.get("incident", getattr(self.instance, "incident", None)):
            raise serializers.ValidationError({"incident": "Wajib diisi bila sumber = INSIDEN."})
        if tipe == "INSPEKSI" and not attrs.get("inspection", getattr(self.instance, "inspection", None)):
            raise serializers.ValidationError({"inspection": "Wajib diisi bila sumber = INSPEKSI."})
        return attrs
