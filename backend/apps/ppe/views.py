from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.permissions import can_view_all
from apps.core.viewsets import HSEManagedViewSet
from apps.notifications.services import notify

from .models import ApdIssue
from .serializers import ApdIssueSerializer


class ApdIssueViewSet(HSEManagedViewSet):
    """
    /api/apd/                  serah terima APD (dicatat Pengawas / HSE)
    /api/apd/{id}/terima/      POST pekerja mengonfirmasi sudah menerima (tanda terima digital)
    """

    serializer_class = ApdIssueSerializer
    filterset_fields = ("penerima", "kategori", "alasan")
    search_fields = ("nomor", "nama_item", "penerima__first_name", "penerima__last_name", "penerima__username")
    ordering_fields = ("tanggal_serah",)

    def get_queryset(self):
        qs = ApdIssue.objects.select_related("penerima", "diserahkan_oleh")
        if not can_view_all(self.request.user):
            qs = qs.filter(penerima=self.request.user)
        return qs

    def perform_create(self, serializer):
        apd = serializer.save(diserahkan_oleh=self.request.user)
        notify([apd.penerima], judul=f"APD diserahkan: {apd.nama_item}",
               pesan=f"{apd.jumlah} x {apd.nama_item}. Konfirmasi penerimaan di aplikasi.", terkait=apd)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def terima(self, request, pk=None):
        apd = self.get_object()
        if apd.penerima_id != request.user.pk:
            raise PermissionDenied("Hanya penerima APD yang dapat mengonfirmasi.")
        if not apd.diterima_pada:
            apd.diterima_pada = timezone.now()
            apd.save(update_fields=["diterima_pada", "updated_at"])
        return Response(self.get_serializer(apd).data)
