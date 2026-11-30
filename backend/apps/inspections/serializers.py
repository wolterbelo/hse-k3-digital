from rest_framework import serializers

from .models import HASIL_NA, HASIL_SESUAI, HASIL_TIDAK, ChecklistTemplate, Inspection, InspectionPhoto


class ChecklistTemplateSerializer(serializers.ModelSerializer):
    tipe_display = serializers.CharField(source="get_tipe_display", read_only=True)

    class Meta:
        model = ChecklistTemplate
        fields = ("id", "nama", "tipe", "tipe_display", "items", "aktif", "updated_at")


class InspectionPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = InspectionPhoto
        fields = ("id", "file", "item_index", "keterangan")


class InspectionSerializer(serializers.ModelSerializer):
    inspektur_nama = serializers.CharField(source="inspektur.nama", read_only=True)
    tipe_display = serializers.CharField(source="get_tipe_display", read_only=True)
    foto = InspectionPhotoSerializer(many=True, read_only=True)

    class Meta:
        model = Inspection
        fields = (
            "id", "nomor", "inspektur", "inspektur_nama", "template", "incident", "tipe", "tipe_display",
            "lokasi", "latitude", "longitude", "tanggal", "checklist_json", "skor", "jumlah_temuan",
            "catatan", "buat_capa_otomatis", "foto", "created_at", "updated_at",
        )
        read_only_fields = ("nomor", "inspektur", "skor", "jumlah_temuan")

    def validate_checklist_json(self, value):
        if not isinstance(value, list) or not value:
            raise serializers.ValidationError("Checklist harus berupa list dan tidak boleh kosong.")
        valid = {HASIL_SESUAI, HASIL_TIDAK, HASIL_NA}
        for i, row in enumerate(value):
            if not isinstance(row, dict) or not row.get("item"):
                raise serializers.ValidationError(f"Baris {i + 1}: field 'item' wajib diisi.")
            if row.get("hasil") not in valid:
                raise serializers.ValidationError(f"Baris {i + 1}: 'hasil' harus salah satu dari {sorted(valid)}.")
        return value
