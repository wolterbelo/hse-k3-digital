import secrets

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Sertifikasi, User


class SertifikasiSerializer(serializers.ModelSerializer):
    status = serializers.CharField(read_only=True)
    user_nama = serializers.CharField(source="user.nama", read_only=True)

    class Meta:
        model = Sertifikasi
        fields = ("id", "user", "user_nama", "nama", "nomor", "penerbit", "berlaku_sampai", "file", "status")


class UserSerializer(serializers.ModelSerializer):
    nama = serializers.CharField(read_only=True)
    role_display = serializers.CharField(source="get_role_display", read_only=True)
    sertifikasi = SertifikasiSerializer(many=True, read_only=True)
    password = serializers.CharField(write_only=True, required=False, min_length=6)

    class Meta:
        model = User
        fields = (
            "id", "username", "password", "first_name", "last_name", "nama", "email",
            "role", "role_display", "nik_karyawan", "departemen", "jabatan", "no_hp",
            "is_active", "sertifikasi",
        )

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        user = User(**validated_data)
        user.set_password(password or secrets.token_urlsafe(12))
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class UserMiniSerializer(serializers.ModelSerializer):
    nama = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "nama", "role", "departemen")


class MeSerializer(serializers.ModelSerializer):
    nama = serializers.CharField(read_only=True)
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "nama", "first_name", "last_name", "email", "role",
                  "role_display", "departemen", "jabatan", "no_hp", "fcm_token")
        read_only_fields = ("id", "username", "role")


class LoginSerializer(TokenObtainPairSerializer):
    """Login mengembalikan token + profil user, supaya aplikasi tidak perlu request kedua."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = MeSerializer(self.user).data
        return data
