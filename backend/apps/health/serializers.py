from rest_framework import serializers

from .models import MedicalCheckup, WorkEnvMeasurement


class MedicalCheckupSerializer(serializers.ModelSerializer):
    pekerja_nama = serializers.CharField(source="pekerja.nama", read_only=True)
    departemen = serializers.CharField(source="pekerja.departemen", read_only=True)
    jenis_display = serializers.CharField(source="get_jenis_display", read_only=True)
    kelaikan_display = serializers.CharField(source="get_kelaikan_display", read_only=True)
    status_jadwal = serializers.CharField(read_only=True)

    class Meta:
        model = MedicalCheckup
        fields = ("id", "pekerja", "pekerja_nama", "departemen", "jenis", "jenis_display", "tanggal", "pemeriksa",
                  "kelaikan", "kelaikan_display", "rekomendasi", "berlaku_sampai", "status_jadwal", "lampiran",
                  "dibuat_oleh", "created_at", "updated_at")
        read_only_fields = ("dibuat_oleh",)


class WorkEnvMeasurementSerializer(serializers.ModelSerializer):
    faktor_display = serializers.CharField(source="get_faktor_display", read_only=True)
    memenuhi = serializers.BooleanField(read_only=True)

    class Meta:
        model = WorkEnvMeasurement
        fields = ("id", "nomor", "tanggal", "lokasi", "faktor", "faktor_display", "parameter", "nilai", "satuan",
                  "nab", "arah", "memenuhi", "pelaksana", "no_laporan", "tindak_lanjut", "lampiran",
                  "dibuat_oleh", "created_at", "updated_at")
        read_only_fields = ("nomor", "dibuat_oleh")
