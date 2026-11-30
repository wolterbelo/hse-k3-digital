from rest_framework import serializers

from .models import ApdIssue


class ApdIssueSerializer(serializers.ModelSerializer):
    penerima_nama = serializers.CharField(source="penerima.nama", read_only=True)
    departemen = serializers.CharField(source="penerima.departemen", read_only=True)
    kategori_display = serializers.CharField(source="get_kategori_display", read_only=True)
    alasan_display = serializers.CharField(source="get_alasan_display", read_only=True)
    diserahkan_oleh_nama = serializers.CharField(source="diserahkan_oleh.nama", read_only=True, default="")
    ganti_berikut = serializers.DateField(read_only=True)
    status_ganti = serializers.CharField(read_only=True)

    class Meta:
        model = ApdIssue
        fields = ("id", "nomor", "penerima", "penerima_nama", "departemen", "kategori", "kategori_display",
                  "nama_item", "merek_tipe", "ukuran", "jumlah", "tanggal_serah", "umur_pakai_bulan",
                  "ganti_berikut", "status_ganti", "alasan", "alasan_display", "catatan", "diserahkan_oleh",
                  "diserahkan_oleh_nama", "diterima_pada", "created_at", "updated_at")
        read_only_fields = ("nomor", "diserahkan_oleh", "diterima_pada")
