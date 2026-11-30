from django.utils import timezone
from rest_framework import mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.permissions import IsHSE, can_view_all

from .models import SOSAlert
from .services import broadcast_sos, kabari_sudah_ditangani


class SOSAlertSerializer(serializers.ModelSerializer):
    pelapor_nama = serializers.CharField(source="pelapor.nama", read_only=True, default=None)
    pelapor_hp = serializers.CharField(source="pelapor.no_hp", read_only=True, default=None)
    device_nama = serializers.CharField(source="device.nama", read_only=True, default=None)
    jenis_display = serializers.CharField(source="get_jenis_display", read_only=True)
    ditangani_oleh_nama = serializers.CharField(source="ditangani_oleh.nama", read_only=True, default=None)
    waktu_respon_detik = serializers.IntegerField(read_only=True)

    class Meta:
        model = SOSAlert
        fields = (
            "id", "pelapor", "pelapor_nama", "pelapor_hp", "sumber", "device", "device_nama", "jenis",
            "jenis_display", "pesan", "lokasi", "latitude", "longitude", "status", "ditangani_oleh",
            "ditangani_oleh_nama", "ditangani_pada", "selesai_pada", "catatan_penanganan",
            "waktu_respon_detik", "incident", "jumlah_siaran", "created_at",
        )
        read_only_fields = ("pelapor", "sumber", "device", "status", "ditangani_oleh", "ditangani_pada",
                            "selesai_pada", "incident", "jumlah_siaran")


class SOSAlertViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
                      viewsets.GenericViewSet):
    """
    POST /api/sos/                    tekan tombol SOS (semua user)
    GET  /api/sos/aktif/              alarm yang belum selesai (dipolling dashboard)
    POST /api/sos/{id}/tangani/       tim HSE merespon
    POST /api/sos/{id}/selesai/       kejadian selesai {"false_alarm": false, "catatan": ""}
    """

    serializer_class = SOSAlertSerializer
    filterset_fields = ("status", "jenis", "sumber")

    def get_queryset(self):
        qs = SOSAlert.objects.select_related("pelapor", "device", "ditangani_oleh")
        if not can_view_all(self.request.user):
            qs = qs.filter(pelapor=self.request.user)
        return qs

    def perform_create(self, serializer):
        alert = serializer.save(pelapor=self.request.user, sumber="MANUAL")
        broadcast_sos(alert)

    @action(detail=False, methods=["get"])
    def aktif(self, request):
        qs = self.get_queryset().filter(status__in=["AKTIF", "DITANGANI"])
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=True, methods=["post"], permission_classes=[IsHSE])
    def tangani(self, request, pk=None):
        alert = self.get_object()
        if alert.status == "AKTIF":
            alert.status = "DITANGANI"
            alert.ditangani_oleh = request.user
            alert.ditangani_pada = timezone.now()
            alert.save()
            if alert.pelapor:
                from apps.notifications.services import notify
                notify([alert.pelapor], "Bantuan sedang menuju lokasi Anda",
                       f"{request.user.nama} merespon SOS Anda.", prioritas="DARURAT", terkait=alert)
            kabari_sudah_ditangani(alert, request.user)
        return Response(self.get_serializer(alert).data)

    @action(detail=True, methods=["post"], permission_classes=[IsHSE])
    def selesai(self, request, pk=None):
        alert = self.get_object()
        false_alarm = str(request.data.get("false_alarm", "false")).lower() in ("1", "true")
        alert.status = "FALSE_ALARM" if false_alarm else "SELESAI"
        alert.selesai_pada = timezone.now()
        alert.catatan_penanganan = request.data.get("catatan", "")
        if not alert.ditangani_pada:
            alert.ditangani_oleh, alert.ditangani_pada = request.user, alert.selesai_pada
        alert.save()
        return Response(self.get_serializer(alert).data)


# ---------------------------------------------------------------------------
# Simulasi / drill tanggap darurat
# ---------------------------------------------------------------------------
from apps.core.viewsets import HSEManagedViewSet  # noqa: E402

from .models import EmergencyDrill  # noqa: E402


class EmergencyDrillSerializer(serializers.ModelSerializer):
    jenis_display = serializers.CharField(source="get_jenis_display", read_only=True)
    hasil_display = serializers.CharField(source="get_hasil_display", read_only=True)
    koordinator_nama = serializers.CharField(source="koordinator.nama", read_only=True, default="")
    durasi_evakuasi_menit = serializers.FloatField(read_only=True)

    class Meta:
        model = EmergencyDrill
        fields = ("id", "nomor", "jenis", "jenis_display", "tanggal", "lokasi", "skenario", "koordinator",
                  "koordinator_nama", "jumlah_peserta", "jam_alarm", "jam_berkumpul", "durasi_evakuasi_menit",
                  "target_menit", "pihak_luar", "hasil", "hasil_display", "temuan", "rekomendasi", "foto",
                  "dibuat_oleh", "created_at", "updated_at")
        read_only_fields = ("nomor", "dibuat_oleh")


class EmergencyDrillViewSet(HSEManagedViewSet):
    serializer_class = EmergencyDrillSerializer
    queryset = EmergencyDrill.objects.select_related("koordinator")
    filterset_fields = ("jenis", "hasil")
    search_fields = ("nomor", "lokasi", "skenario")
    ordering_fields = ("tanggal",)
