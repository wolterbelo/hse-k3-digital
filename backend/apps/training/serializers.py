from rest_framework import serializers

from apps.core.viewsets import ReplaceNestedMixin

from .models import ToolboxAttendance, ToolboxMeeting, Training, TrainingParticipant


class _PesertaBase(serializers.ModelSerializer):
    id = serializers.UUIDField(required=False)
    nama_tampil = serializers.CharField(read_only=True)
    departemen = serializers.CharField(source="user.departemen", read_only=True, default="")

    def validate(self, attrs):
        if not attrs.get("user") and not str(attrs.get("nama", "")).strip():
            raise serializers.ValidationError("Pilih karyawan atau isi nama peserta.")
        return attrs


class TrainingParticipantSerializer(_PesertaBase):
    lulus = serializers.BooleanField(read_only=True, allow_null=True)

    class Meta:
        model = TrainingParticipant
        fields = ("id", "user", "nama", "nama_tampil", "departemen", "perusahaan", "hadir",
                  "nilai_pre", "nilai_post", "lulus")


class TrainingSerializer(ReplaceNestedMixin, serializers.ModelSerializer):
    nested_field, nested_model, nested_fk = "peserta", TrainingParticipant, "training"

    jenis_display = serializers.CharField(source="get_jenis_display", read_only=True)
    peserta = TrainingParticipantSerializer(many=True, required=False)
    jumlah_peserta = serializers.SerializerMethodField()
    jam_orang = serializers.SerializerMethodField()

    class Meta:
        model = Training
        fields = ("id", "nomor", "jenis", "jenis_display", "judul", "tanggal", "durasi_jam", "instruktur", "lembaga",
                  "lokasi", "materi", "nilai_lulus", "peserta", "jumlah_peserta", "jam_orang", "dibuat_oleh",
                  "created_at", "updated_at")
        read_only_fields = ("nomor", "dibuat_oleh")

    def get_jumlah_peserta(self, obj):
        return sum(1 for p in obj.peserta.all() if p.hadir)

    def get_jam_orang(self, obj):
        return float(obj.durasi_jam) * self.get_jumlah_peserta(obj)


class ToolboxAttendanceSerializer(_PesertaBase):
    class Meta:
        model = ToolboxAttendance
        fields = ("id", "user", "nama", "nama_tampil", "departemen", "perusahaan", "cara", "created_at")
        read_only_fields = ("created_at",)


class ToolboxMeetingSerializer(ReplaceNestedMixin, serializers.ModelSerializer):
    nested_field, nested_model, nested_fk = "peserta", ToolboxAttendance, "meeting"

    pemimpin_nama = serializers.CharField(source="pemimpin.nama", read_only=True)
    peserta = ToolboxAttendanceSerializer(many=True, required=False)
    jumlah_peserta = serializers.SerializerMethodField()
    saya_hadir = serializers.SerializerMethodField()

    class Meta:
        model = ToolboxMeeting
        fields = ("id", "nomor", "waktu", "lokasi", "topik", "materi", "bahaya_hari_ini", "pemimpin",
                  "pemimpin_nama", "durasi_menit", "foto", "peserta", "jumlah_peserta", "saya_hadir",
                  "created_at", "updated_at")
        read_only_fields = ("nomor",)
        extra_kwargs = {"pemimpin": {"required": False}}

    def get_jumlah_peserta(self, obj):
        return len(obj.peserta.all())

    def get_saya_hadir(self, obj):
        req = self.context.get("request")
        if not req:
            return False
        return any(p.user_id == req.user.pk for p in obj.peserta.all())
