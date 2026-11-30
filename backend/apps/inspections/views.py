from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.core.permissions import IsHSEOrReadOnly

from .models import ChecklistTemplate, Inspection, InspectionPhoto
from .serializers import ChecklistTemplateSerializer, InspectionPhotoSerializer, InspectionSerializer
from .services import after_inspection_created


class ChecklistTemplateViewSet(viewsets.ModelViewSet):
    serializer_class = ChecklistTemplateSerializer
    permission_classes = [IsHSEOrReadOnly]
    filterset_fields = ("tipe", "aktif")
    queryset = ChecklistTemplate.objects.all()


class InspectionViewSet(viewsets.ModelViewSet):
    """Inspeksi dilakukan oleh Pengawas / HSE Officer. Semua user login boleh melihat hasilnya."""

    serializer_class = InspectionSerializer
    permission_classes = [IsHSEOrReadOnly]
    parser_classes = (JSONParser, MultiPartParser, FormParser)
    filterset_fields = ("tipe", "inspektur", "incident")
    search_fields = ("nomor", "lokasi", "catatan")
    ordering_fields = ("tanggal", "skor")

    def get_queryset(self):
        return Inspection.objects.select_related("inspektur", "template").prefetch_related("foto")

    def perform_create(self, serializer):
        inspection = serializer.save(inspektur=self.request.user)
        after_inspection_created(inspection)

    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser, FormParser])
    def foto(self, request, pk=None):
        insp = self.get_object()
        files = request.FILES.getlist("file")
        if not files:
            return Response({"detail": "Kirim minimal 1 file pada field 'file'."}, status=400)
        idx = request.data.get("item_index")
        created = [
            InspectionPhoto.objects.create(inspection=insp, file=f, item_index=idx or None,
                                           keterangan=request.data.get("keterangan", ""))
            for f in files
        ]
        return Response(InspectionPhotoSerializer(created, many=True, context={"request": request}).data,
                        status=status.HTTP_201_CREATED)
