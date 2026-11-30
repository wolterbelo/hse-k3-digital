from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils.dateparse import parse_date

from apps.core.viewsets import HSEManagedViewSet

from .models import WasteLog, WasteType
from .serializers import WasteLogSerializer, WasteTypeSerializer
from .services import neraca


class WasteTypeViewSet(HSEManagedViewSet):
    serializer_class = WasteTypeSerializer
    queryset = WasteType.objects.all()
    filterset_fields = ("aktif",)
    search_fields = ("kode", "nama")
    pagination_class = None


class WasteLogViewSet(HSEManagedViewSet):
    """
    /api/limbah/log/            logbook masuk / keluar
    /api/limbah/log/neraca/     neraca per jenis (?sampai=YYYY-MM-DD)
    """

    serializer_class = WasteLogSerializer
    queryset = WasteLog.objects.select_related("jenis", "dibuat_oleh")
    filterset_fields = {"jenis": ["exact"], "arah": ["exact"], "tanggal": ["gte", "lte"]}
    search_fields = ("jenis__kode", "jenis__nama", "sumber", "tujuan", "no_manifest")
    ordering_fields = ("tanggal",)

    @action(detail=False, methods=["get"])
    def neraca(self, request):
        sampai = parse_date(request.query_params.get("sampai") or "")
        return Response(neraca(sampai))
