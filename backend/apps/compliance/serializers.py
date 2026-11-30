from rest_framework import serializers

from .models import CompanyProfile, ControlledDocument, DocumentRevision, P2K3Meeting


class CompanyProfileSerializer(serializers.ModelSerializer):
    jumlah_tenaga_kerja = serializers.IntegerField(read_only=True)
    logo_url = serializers.SerializerMethodField()

    def get_logo_url(self, obj):
        # alamat relatif (/media/logo/...), dibuka lewat domain yang sama oleh web & dokumen cetak
        if not obj.logo:
            return ""
        return f"{obj.logo.url}?v={int(obj.updated_at.timestamp())}"

    class Meta:
        model = CompanyProfile
        exclude = ("created_at", "updated_at")
        read_only_fields = ("logo",)


class P2K3MeetingSerializer(serializers.ModelSerializer):
    class Meta:
        model = P2K3Meeting
        fields = ("id", "nomor", "tanggal", "tempat", "pimpinan_rapat", "notulis", "peserta", "agenda",
                  "pembahasan", "keputusan", "dibuat_oleh", "created_at", "updated_at")
        read_only_fields = ("nomor", "dibuat_oleh")

    def validate_keputusan(self, rows):
        for i, r in enumerate(rows, 1):
            if not str(r.get("uraian", "")).strip():
                raise serializers.ValidationError(f"Keputusan {i}: uraian wajib diisi.")
        return rows


class DocumentRevisionSerializer(serializers.ModelSerializer):
    jenis_display = serializers.CharField(source="get_jenis_display", read_only=True)
    oleh_nama = serializers.CharField(source="oleh.nama", read_only=True, default="")

    class Meta:
        model = DocumentRevision
        fields = ("id", "jenis", "jenis_display", "revisi", "tanggal_berlaku", "tanggal_tinjau", "file",
                  "ringkasan", "oleh", "oleh_nama", "created_at")


class ControlledDocumentSerializer(serializers.ModelSerializer):
    jenis_display = serializers.CharField(source="get_jenis_display", read_only=True)
    elemen_display = serializers.CharField(source="get_elemen_display", read_only=True)
    status = serializers.CharField(read_only=True)
    riwayat = DocumentRevisionSerializer(many=True, read_only=True)
    # Diisi pengguna saat mengubah dokumen; disimpan ke riwayat, bukan ke dokumen.
    ringkasan_perubahan = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = ControlledDocument
        fields = ("id", "kode", "judul", "jenis", "jenis_display", "elemen", "elemen_display", "revisi",
                  "tanggal_berlaku", "tanggal_tinjau", "pemilik", "distribusi", "dasar_hukum", "file", "dicabut",
                  "status", "catatan", "riwayat", "ringkasan_perubahan", "created_at", "updated_at")

    def validate(self, attrs):
        inst = self.instance
        if inst is not None and "revisi" in attrs:
            if attrs["revisi"] < inst.revisi:
                raise serializers.ValidationError({"revisi": f"Nomor revisi tidak boleh turun (saat ini rev. {inst.revisi})."})
            if attrs["revisi"] > inst.revisi and not (attrs.get("ringkasan_perubahan") or "").strip():
                raise serializers.ValidationError(
                    {"ringkasan_perubahan": "Isi ringkasan perubahan untuk revisi baru (apa yang diubah dan alasannya)."})
        return attrs

    def create(self, validated):
        self._ringkasan = validated.pop("ringkasan_perubahan", "")
        return super().create(validated)

    def update(self, instance, validated):
        self._ringkasan = validated.pop("ringkasan_perubahan", "")
        return super().update(instance, validated)
