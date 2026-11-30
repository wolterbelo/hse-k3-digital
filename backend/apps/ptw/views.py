from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.core.bukti import wajib_bukti

from apps.core.permissions import ADMIN, HSE_OFFICER, PENGAWAS, can_view_all, is_hse, role_of
from apps.notifications.services import notify, users_by_role

from .models import PermitToWork, PTWApproval
from .serializers import DecisionSerializer, PermitToWorkSerializer


def notify_new_ptw(ptw):
    notify(
        users_by_role(PENGAWAS),
        judul=f"PTW baru menunggu persetujuan: {ptw.nomor}",
        pesan=f"{ptw.get_jenis_pekerjaan_display()} - {ptw.judul}\nLokasi: {ptw.lokasi}\nPemohon: {ptw.pemohon.nama}",
        terkait=ptw,
    )


class PermitToWorkViewSet(viewsets.ModelViewSet):
    """
    /api/ptw/                    GET list, POST ajukan PTW
    /api/ptw/{id}/setujui/       POST (Pengawas -> tahap 1, HSE -> tahap 2 / aktif)
    /api/ptw/{id}/tolak/         POST
    /api/ptw/{id}/tutup/         POST multipart pekerjaan selesai: WAJIB file "bukti" (scan PTW bertanda tangan)
    /api/ptw/{id}/batalkan/      POST oleh pemohon
    """

    serializer_class = PermitToWorkSerializer
    filterset_fields = {"status": ["exact", "in"], "jenis_pekerjaan": ["exact"], "pemohon": ["exact"]}
    search_fields = ("nomor", "judul", "lokasi", "kontraktor")
    ordering_fields = ("mulai", "created_at")

    def get_queryset(self):
        qs = PermitToWork.objects.select_related("pemohon").prefetch_related("approvals__approver")
        if not can_view_all(self.request.user):
            qs = qs.filter(pemohon=self.request.user)
        return qs

    def perform_create(self, serializer):
        ptw = serializer.save(pemohon=self.request.user, status="DIAJUKAN")
        notify_new_ptw(ptw)

    def perform_update(self, serializer):
        if serializer.instance.status not in ("DRAFT", "DIAJUKAN"):
            raise PermissionDenied("PTW yang sudah diproses tidak bisa diubah.")
        serializer.save()

    def _decide(self, request, keputusan):
        ptw = self.get_object()
        role = role_of(request.user)
        catatan = DecisionSerializer(data=request.data)
        catatan.is_valid(raise_exception=True)
        catatan = catatan.validated_data["catatan"]

        if ptw.status == "DIAJUKAN" and role in (PENGAWAS, ADMIN):
            tahap, next_ok = "PENGAWAS", "DISETUJUI_PENGAWAS"
        elif ptw.status == "DISETUJUI_PENGAWAS" and role in (HSE_OFFICER, ADMIN):
            tahap, next_ok = "HSE", "AKTIF"
        else:
            raise PermissionDenied(
                f"Status PTW '{ptw.get_status_display()}' tidak dapat diproses oleh peran Anda."
            )

        PTWApproval.objects.create(ptw=ptw, tahap=tahap, approver=request.user, keputusan=keputusan, catatan=catatan)
        ptw.status = next_ok if keputusan == "DISETUJUI" else "DITOLAK"
        ptw.save(update_fields=["status", "updated_at"])

        notify([ptw.pemohon], judul=f"PTW {ptw.nomor}: {ptw.get_status_display()}",
               pesan=catatan or f"PTW Anda {ptw.get_status_display().lower()}.", terkait=ptw)
        if ptw.status == "DISETUJUI_PENGAWAS":
            notify(users_by_role(HSE_OFFICER), judul=f"PTW {ptw.nomor} menunggu persetujuan HSE",
                   pesan=f"{ptw.judul} - {ptw.lokasi}", terkait=ptw)
        ptw = self.get_queryset().get(pk=ptw.pk)  # muat ulang agar riwayat approval terbaru ikut tampil
        return Response(self.get_serializer(ptw).data)

    @action(detail=True, methods=["post"])
    def setujui(self, request, pk=None):
        return self._decide(request, "DISETUJUI")

    @action(detail=True, methods=["post"])
    def tolak(self, request, pk=None):
        return self._decide(request, "DITOLAK")

    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser, FormParser, JSONParser])
    def tutup(self, request, pk=None):
        ptw = self.get_object()
        if ptw.status != "AKTIF":
            raise ValidationError("Hanya PTW berstatus AKTIF yang bisa ditutup.")
        if not (is_hse(request.user) or ptw.pemohon_id == request.user.pk):
            raise PermissionDenied()
        ptw.bukti_penutupan = wajib_bukti(request, "bukti", "Scan PTW bertanda tangan",
                                          "PTW tetap AKTIF sampai bukti penutupan diunggah.")
        ptw.status = "SELESAI"
        ptw.ditutup_pada = timezone.now()
        ptw.catatan_penutupan = request.data.get("catatan", "")
        ptw.save()
        return Response(self.get_serializer(ptw).data)

    @action(detail=True, methods=["post"])
    def batalkan(self, request, pk=None):
        ptw = self.get_object()
        if ptw.pemohon_id != request.user.pk and not is_hse(request.user):
            raise PermissionDenied()
        if ptw.status not in ("DRAFT", "DIAJUKAN", "DISETUJUI_PENGAWAS"):
            raise ValidationError("PTW ini tidak bisa dibatalkan.")
        ptw.status = "DIBATALKAN"
        ptw.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(ptw).data)
