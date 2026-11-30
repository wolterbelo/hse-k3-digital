from rest_framework import serializers

from .models import PermitToWork, PTWApproval


class PTWApprovalSerializer(serializers.ModelSerializer):
    approver_nama = serializers.CharField(source="approver.nama", read_only=True)

    class Meta:
        model = PTWApproval
        fields = ("id", "tahap", "approver", "approver_nama", "keputusan", "catatan", "created_at")


class PermitToWorkSerializer(serializers.ModelSerializer):
    pemohon_nama = serializers.CharField(source="pemohon.nama", read_only=True)
    jenis_display = serializers.CharField(source="get_jenis_pekerjaan_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    approvals = PTWApprovalSerializer(many=True, read_only=True)

    class Meta:
        model = PermitToWork
        fields = (
            "id", "nomor", "pemohon", "pemohon_nama", "jenis_pekerjaan", "jenis_display", "judul",
            "deskripsi", "lokasi", "latitude", "longitude", "mulai", "selesai", "jumlah_pekerja",
            "kontraktor", "bahaya", "pengendalian", "apd", "status", "status_display",
            "ditutup_pada", "catatan_penutupan", "bukti_penutupan", "approvals", "created_at", "updated_at",
        )
        read_only_fields = ("nomor", "pemohon", "status", "ditutup_pada", "catatan_penutupan", "bukti_penutupan")

    def validate(self, attrs):
        mulai = attrs.get("mulai", getattr(self.instance, "mulai", None))
        selesai = attrs.get("selesai", getattr(self.instance, "selesai", None))
        if mulai and selesai and selesai <= mulai:
            raise serializers.ValidationError({"selesai": "Waktu selesai harus setelah waktu mulai."})
        return attrs


class DecisionSerializer(serializers.Serializer):
    catatan = serializers.CharField(required=False, allow_blank=True, default="")
