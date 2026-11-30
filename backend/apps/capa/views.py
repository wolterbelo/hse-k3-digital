from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.core.bukti import wajib_bukti
from apps.core.permissions import HSE_OFFICER, IsHSE, can_view_all, is_hse
from apps.notifications.services import notify, users_by_role

from .models import CorrectiveAction
from .serializers import CorrectiveActionSerializer


class CorrectiveActionViewSet(viewsets.ModelViewSet):
    """
    /api/capa/                       GET list (?terlambat=1), POST buat (HSE)
    /api/capa/{id}/mulai/            POST PIC mulai mengerjakan
    /api/capa/{id}/selesai/          POST multipart PIC lapor selesai: WAJIB file "bukti"
    /api/capa/{id}/verifikasi/       POST HSE verifikasi {"diterima": true/false}
    """

    serializer_class = CorrectiveActionSerializer
    parser_classes = (JSONParser, MultiPartParser, FormParser)
    filterset_fields = ("status", "sumber_tipe", "pic", "prioritas", "incident", "inspection")
    search_fields = ("nomor", "judul", "tindakan")
    ordering_fields = ("tenggat", "created_at")

    def get_queryset(self):
        qs = CorrectiveAction.objects.select_related("pic", "incident", "inspection")
        user = self.request.user
        if not can_view_all(user):
            qs = qs.filter(pic=user)
        if self.request.query_params.get("terlambat") in ("1", "true"):
            qs = qs.filter(Q(status__in=["TERBUKA", "PROSES"]), tenggat__lt=timezone.localdate())
        return qs

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "verifikasi"):
            return [IsHSE()]
        return super().get_permissions()

    def perform_create(self, serializer):
        capa = serializer.save(dibuat_oleh=self.request.user)
        notify([capa.pic], judul=f"CAPA baru untuk Anda: {capa.nomor}",
               pesan=f"{capa.judul}\nTenggat: {capa.tenggat:%d-%m-%Y}", terkait=capa)

    def _check_pic(self, capa):
        if capa.pic_id != self.request.user.pk and not is_hse(self.request.user):
            raise PermissionDenied("Hanya PIC atau tim HSE yang bisa memperbarui CAPA ini.")

    @action(detail=True, methods=["post"])
    def mulai(self, request, pk=None):
        capa = self.get_object()
        self._check_pic(capa)
        if capa.status != "TERBUKA":
            raise ValidationError("CAPA sudah berjalan.")
        capa.status = "PROSES"
        capa.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(capa).data)

    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser, FormParser, JSONParser])
    def selesai(self, request, pk=None):
        capa = self.get_object()
        self._check_pic(capa)
        if capa.status not in ("TERBUKA", "PROSES"):
            raise ValidationError("CAPA tidak dalam status yang bisa diselesaikan.")
        capa.bukti = wajib_bukti(request, "bukti", "Bukti penyelesaian",
                                 "CAPA tetap terbuka sampai foto / dokumen bukti tindakan diunggah.")
        capa.status = "SELESAI"
        capa.selesai_pada = timezone.now()
        capa.catatan_penyelesaian = request.data.get("catatan", "")
        capa.save()
        notify(users_by_role(HSE_OFFICER), judul=f"CAPA {capa.nomor} menunggu verifikasi",
               pesan=f"{capa.judul} - diselesaikan oleh {capa.pic.nama}", terkait=capa)
        return Response(self.get_serializer(capa).data)

    @action(detail=True, methods=["post"])
    def verifikasi(self, request, pk=None):
        capa = self.get_object()
        if capa.status != "SELESAI":
            raise ValidationError("Hanya CAPA berstatus SELESAI yang bisa diverifikasi.")
        diterima = str(request.data.get("diterima", "true")).lower() in ("1", "true", "ya")
        if diterima and not capa.bukti:
            raise ValidationError("CAPA belum memiliki bukti penyelesaian, tidak bisa ditutup. Kembalikan ke PIC.")
        capa.status = "TERVERIFIKASI" if diterima else "PROSES"
        capa.diverifikasi_oleh = request.user
        capa.diverifikasi_pada = timezone.now()
        capa.save()
        notify([capa.pic], judul=f"CAPA {capa.nomor} {'diterima' if diterima else 'dikembalikan'}",
               pesan=request.data.get("catatan", "") or capa.judul, terkait=capa)
        return Response(self.get_serializer(capa).data)
