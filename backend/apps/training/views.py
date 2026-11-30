from datetime import timedelta

from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.permissions import can_view_all
from apps.core.viewsets import HSEManagedViewSet

from .models import ToolboxAttendance, ToolboxMeeting, Training
from .serializers import ToolboxMeetingSerializer, TrainingSerializer


class TrainingViewSet(HSEManagedViewSet):
    """/api/pelatihan/ - pekerja hanya melihat pelatihan yang ia ikuti."""

    serializer_class = TrainingSerializer
    filterset_fields = ("jenis",)
    search_fields = ("nomor", "judul", "instruktur", "lembaga")
    ordering_fields = ("tanggal",)

    def get_queryset(self):
        qs = Training.objects.prefetch_related("peserta__user", "peserta__training")
        if not can_view_all(self.request.user):
            qs = qs.filter(peserta__user=self.request.user).distinct()
        return qs


class ToolboxMeetingViewSet(HSEManagedViewSet):
    """
    /api/toolbox/               GET daftar (semua user), POST buat (Pengawas / HSE)
    /api/toolbox/hari-ini/      GET meeting 24 jam terakhir (untuk HP pekerja)
    /api/toolbox/{id}/hadir/    POST pekerja mengonfirmasi kehadiran dirinya sendiri dari HP
    """

    serializer_class = ToolboxMeetingSerializer
    queryset = ToolboxMeeting.objects.select_related("pemimpin").prefetch_related("peserta__user")
    filterset_fields = ("pemimpin",)
    search_fields = ("nomor", "topik", "lokasi")
    ordering_fields = ("waktu",)

    def perform_create(self, serializer):
        serializer.save(pemimpin=serializer.validated_data.get("pemimpin") or self.request.user)

    @action(detail=False, methods=["get"], url_path="hari-ini")
    def hari_ini(self, request):
        sejak = timezone.now() - timedelta(hours=24)
        qs = self.get_queryset().filter(waktu__gte=sejak)
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def hadir(self, request, pk=None):
        meeting = self.get_object()
        if meeting.waktu < timezone.now() - timedelta(hours=24):
            raise ValidationError("Konfirmasi hadir hanya bisa dalam 24 jam setelah toolbox meeting.")
        ToolboxAttendance.objects.get_or_create(meeting=meeting, user=request.user, defaults={"cara": "HP"})
        meeting = self.get_queryset().get(pk=meeting.pk)
        return Response(self.get_serializer(meeting).data)
