from rest_framework import serializers

from .models import WasteLog, WasteType


class WasteTypeSerializer(serializers.ModelSerializer):
    karakteristik_display = serializers.CharField(source="get_karakteristik_display", read_only=True)

    class Meta:
        model = WasteType
        fields = ("id", "kode", "nama", "kategori", "karakteristik", "karakteristik_display", "satuan",
                  "masa_simpan_hari", "aktif")


class WasteLogSerializer(serializers.ModelSerializer):
    jenis_kode = serializers.CharField(source="jenis.kode", read_only=True)
    jenis_nama = serializers.CharField(source="jenis.nama", read_only=True)
    satuan = serializers.CharField(source="jenis.satuan", read_only=True)
    arah_display = serializers.CharField(source="get_arah_display", read_only=True)
    dibuat_oleh_nama = serializers.CharField(source="dibuat_oleh.nama", read_only=True, default="")

    class Meta:
        model = WasteLog
        fields = ("id", "jenis", "jenis_kode", "jenis_nama", "satuan", "arah", "arah_display", "tanggal", "jumlah",
                  "sumber", "kemasan", "tujuan", "no_manifest", "catatan", "dibuat_oleh", "dibuat_oleh_nama",
                  "created_at")
        read_only_fields = ("dibuat_oleh",)

    def validate(self, attrs):
        if attrs.get("jumlah") is not None and attrs["jumlah"] <= 0:
            raise serializers.ValidationError({"jumlah": "Jumlah harus lebih dari 0."})
        if attrs.get("arah") == "KELUAR" and not attrs.get("tujuan"):
            raise serializers.ValidationError({"tujuan": "Isi nama pengangkut / pengolah berizin."})
        return attrs
