from rest_framework import serializers

from apps.core.permissions import is_hse

from .models import Hiradc, Jsa


class HiradcSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    ringkasan = serializers.DictField(read_only=True)
    dibuat_oleh_nama = serializers.CharField(source="dibuat_oleh.nama", read_only=True, default="")
    disetujui_oleh_nama = serializers.CharField(source="disetujui_oleh.nama", read_only=True, default="")

    class Meta:
        model = Hiradc
        fields = ("id", "nomor", "judul", "departemen", "area", "tanggal", "tanggal_tinjau", "revisi", "items",
                  "ringkasan", "status", "status_display", "dibuat_oleh", "dibuat_oleh_nama", "disetujui_oleh",
                  "disetujui_oleh_nama", "disetujui_pada", "bukti_persetujuan", "created_at", "updated_at")
        read_only_fields = ("nomor", "status", "dibuat_oleh", "disetujui_oleh", "disetujui_pada", "bukti_persetujuan")

    def validate_items(self, items):
        if not isinstance(items, list):
            raise serializers.ValidationError("Harus berupa daftar baris.")
        for i, it in enumerate(items, 1):
            if not str(it.get("bahaya", "")).strip():
                raise serializers.ValidationError(f"Baris {i}: kolom bahaya wajib diisi.")
            for k in ("peluang", "keparahan"):
                try:
                    v = int(it.get(k))
                except (TypeError, ValueError):
                    raise serializers.ValidationError(f"Baris {i}: {k} harus angka 1-5.")
                if not 1 <= v <= 5:
                    raise serializers.ValidationError(f"Baris {i}: {k} harus angka 1-5.")
                it[k] = v
            for k in ("peluang_sisa", "keparahan_sisa"):
                if it.get(k) in ("", None):
                    it[k] = None
                else:
                    it[k] = int(it[k])
        return items


class JsaSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    ptw_nomor = serializers.CharField(source="ptw.nomor", read_only=True, default="")
    dibuat_oleh_nama = serializers.CharField(source="dibuat_oleh.nama", read_only=True, default="")
    disetujui_oleh_nama = serializers.CharField(source="disetujui_oleh.nama", read_only=True, default="")
    bisa_ubah = serializers.SerializerMethodField()

    def get_bisa_ubah(self, obj):
        """True bila pengguna yang sedang login boleh mengubah / menghapus JSA ini."""
        req = self.context.get("request")
        user = getattr(req, "user", None)
        if not user or not user.is_authenticated:
            return False
        if is_hse(user):
            return True
        return obj.dibuat_oleh_id == user.pk and obj.status == "DRAFT"

    class Meta:
        model = Jsa
        fields = ("id", "nomor", "pekerjaan", "lokasi", "departemen", "tanggal", "ptw", "ptw_nomor", "apd",
                  "peralatan", "langkah", "status", "status_display", "dibuat_oleh", "dibuat_oleh_nama",
                  "disetujui_oleh", "disetujui_oleh_nama", "disetujui_pada", "bukti_persetujuan", "bisa_ubah", "created_at", "updated_at")
        read_only_fields = ("nomor", "status", "dibuat_oleh", "disetujui_oleh", "disetujui_pada", "bukti_persetujuan")

    def validate_langkah(self, rows):
        if not rows:
            raise serializers.ValidationError("Isi minimal satu langkah pekerjaan.")
        for i, r in enumerate(rows, 1):
            if not str(r.get("langkah", "")).strip():
                raise serializers.ValidationError(f"Langkah {i}: uraian langkah wajib diisi.")
        return rows
