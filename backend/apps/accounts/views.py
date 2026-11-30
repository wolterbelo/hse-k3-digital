from datetime import timedelta

from django.utils import timezone
from rest_framework import generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.core.permissions import IsAdminRole, can_view_all, is_hse

from .models import Sertifikasi, User
from .serializers import LoginSerializer, MeSerializer, SertifikasiSerializer, UserSerializer


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


class MeView(generics.RetrieveUpdateAPIView):
    """GET profil sendiri, PATCH untuk update no_hp / fcm_token dari aplikasi mobile."""

    serializer_class = MeSerializer

    def get_object(self):
        return self.request.user


class PushTokenView(APIView):
    """
    POST   /api/auth/push-token/        {"token": "<FCM token>"}  daftarkan HP ini untuk push notification
    DELETE /api/auth/push-token/        hapus pendaftaran (dipanggil saat keluar)
    POST   /api/auth/push-token/tes/    kirim notifikasi uji ke HP sendiri ({"darurat": true} = bunyi SOS)
    Satu HP hanya terdaftar untuk satu akun: token yang sama dilepas dari akun lain.
    """

    def post(self, request):
        token = str(request.data.get("token", "")).strip()
        if not token or len(token) > 255:
            return Response({"detail": "Token tidak valid."}, status=400)
        User.objects.filter(fcm_token=token).exclude(pk=request.user.pk).update(fcm_token="")
        if request.user.fcm_token != token:
            request.user.fcm_token = token
            request.user.save(update_fields=["fcm_token"])
        return Response({"terdaftar": True})

    def delete(self, request):
        request.user.fcm_token = ""
        request.user.save(update_fields=["fcm_token"])
        return Response(status=204)


class PushTestView(APIView):
    def post(self, request):
        from apps.notifications.providers import PROVIDERS, SkipSend

        darurat = str(request.data.get("darurat", "false")).lower() in ("1", "true")
        try:
            PROVIDERS["PUSH"].send(
                request.user, "Tes notifikasi SOS" if darurat else "Tes notifikasi",
                "Jika Anda melihat dan mendengar ini, notifikasi ke HP Anda sudah berfungsi.",
                "DARURAT" if darurat else "NORMAL", {"tipe": "tes", "id": ""},
            )
        except SkipSend as e:
            return Response({"terkirim": False, "detail": str(e)}, status=400)
        except Exception as e:  # noqa: BLE001 - tampilkan alasan ke admin
            return Response({"terkirim": False, "detail": f"Gagal mengirim: {e}"}, status=502)
        return Response({"terkirim": True})


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    filterset_fields = ("role", "departemen", "is_active")
    search_fields = ("username", "first_name", "last_name", "nik_karyawan")

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsAdminRole()]

    def get_queryset(self):
        qs = User.objects.prefetch_related("sertifikasi")
        if can_view_all(self.request.user):
            return qs
        return qs.filter(pk=self.request.user.pk)


class SertifikasiViewSet(viewsets.ModelViewSet):
    serializer_class = SertifikasiSerializer
    parser_classes = (JSONParser, MultiPartParser, FormParser)
    filterset_fields = ("user",)

    search_fields = ("nama", "nomor", "penerbit", "user__first_name", "user__last_name", "user__username")
    ordering_fields = ("berlaku_sampai",)

    def get_queryset(self):
        qs = Sertifikasi.objects.select_related("user")
        if self.request.query_params.get("jatuh_tempo") in ("1", "true"):
            # sudah habis atau habis dalam 60 hari
            qs = qs.filter(berlaku_sampai__lte=timezone.localdate() + timedelta(days=60))
        if can_view_all(self.request.user):
            return qs
        return qs.filter(user=self.request.user)

    def perform_create(self, serializer):
        # pekerja hanya boleh menambah sertifikat miliknya sendiri
        if not is_hse(self.request.user):
            serializer.save(user=self.request.user)
        else:
            serializer.save()
