from rest_framework import serializers

from apps.core.bukti import cek_file_bukti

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
                  "bukti_cabut", "status", "catatan", "riwayat", "ringkasan_perubahan", "created_at", "updated_at")

    def validate_file(self, f):
        return cek_file_bukti(f, "file", "File dokumen") if f else f

    def validate_bukti_cabut(self, f):
        return cek_file_bukti(f, "bukti_cabut", "Bukti pencabutan") if f else f

    def _wajib_file_baru(self, attrs):
        """
        Perubahan status dokumen hanya sah bila file pendukungnya diunggah DALAM permintaan yang sama:
        - dicabut / tidak berlaku          -> bukti_cabut (memo / berita acara pencabutan)
        - revisi naik, perpanjangan (tanggal berlaku / tinjau berubah), diberlakukan kembali -> file dokumen baru
        Tanpa file, permintaan ditolak dan status dokumen tidak berubah.
        """
        inst = self.instance
        if inst is None:
            return
        akan_dicabut = attrs.get("dicabut", inst.dicabut)
        if akan_dicabut and not inst.dicabut and not attrs.get("bukti_cabut"):
            raise serializers.ValidationError({"bukti_cabut": (
                "Unggah bukti pencabutan (scan memo / berita acara) terlebih dahulu. "
                "Dokumen tetap berstatus berlaku sampai bukti diunggah.")})
        if attrs.get("file"):
            return
        alasan = None
        tanggal_berubah = any(k in attrs and attrs[k] != getattr(inst, k) for k in ("tanggal_berlaku", "tanggal_tinjau"))
        if not inst.file and tanggal_berubah:
            raise serializers.ValidationError({"file": (
                "Dokumen ini belum punya file. Isi tanggal berlaku bersamaan dengan mengunggah file dokumen "
                "yang sudah disahkan (scan / PDF).")})
        if inst.dicabut and not akan_dicabut:
            alasan = "Memberlakukan kembali dokumen"
        elif attrs.get("revisi", inst.revisi) > inst.revisi:
            alasan = "Naik revisi"
        elif not akan_dicabut and any(k in attrs and attrs[k] != getattr(inst, k)
                                      for k in ("tanggal_berlaku", "tanggal_tinjau")):
            alasan = "Perpanjangan / perubahan masa berlaku"
        if alasan:
            raise serializers.ValidationError({"file": (
                f"{alasan} wajib disertai file dokumen baru (scan / PDF). "
                "Status dokumen tidak diubah sampai file diunggah.")})

    def validate(self, attrs):
        inst = self.instance
        if inst is not None and "revisi" in attrs:
            if attrs["revisi"] < inst.revisi:
                raise serializers.ValidationError({"revisi": f"Nomor revisi tidak boleh turun (saat ini rev. {inst.revisi})."})
            if attrs["revisi"] > inst.revisi and not (attrs.get("ringkasan_perubahan") or "").strip():
                raise serializers.ValidationError(
                    {"ringkasan_perubahan": "Isi ringkasan perubahan untuk revisi baru (apa yang diubah dan alasannya)."})
        self._wajib_file_baru(attrs)
        ada_file = attrs.get("file") or (inst is not None and inst.file and attrs.get("file", True) is not None)
        berlaku = attrs["tanggal_berlaku"] if "tanggal_berlaku" in attrs else getattr(inst, "tanggal_berlaku", None)
        if ada_file and not berlaku:
            raise serializers.ValidationError({"tanggal_berlaku": "Isi tanggal berlaku dokumen yang diunggah."})
        return attrs

    def create(self, validated):
        self._ringkasan = validated.pop("ringkasan_perubahan", "")
        return super().create(validated)

    def update(self, instance, validated):
        self._ringkasan = validated.pop("ringkasan_perubahan", "")
        if instance.dicabut and validated.get("dicabut") is False:
            validated["bukti_cabut"] = None  # bukti lama tetap tersimpan di riwayat (catatan CABUT)
        return super().update(instance, validated)
