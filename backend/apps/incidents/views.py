from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.core.bukti import wajib_bukti
from apps.core.permissions import IsHSE, can_view_all, is_hse
from apps.notifications.services import notify

from .models import Incident, IncidentLog, IncidentPhoto
from .serializers import IncidentPhotoSerializer, IncidentSerializer, IncidentVerifySerializer
from .services import after_incident_created


class IncidentViewSet(viewsets.ModelViewSet):
    """
    /api/incidents/                 GET list, POST lapor baru
    /api/incidents/{id}/            GET detail, PATCH, DELETE
    /api/incidents/{id}/verifikasi/ POST (HSE) ubah status + catatan.
                                    Menutup (status SELESAI) WAJIB multipart dengan file "bukti"
                                    (laporan investigasi / berita acara penutupan).
    /api/incidents/{id}/foto/       POST multipart upload foto
    """

    serializer_class = IncidentSerializer
    parser_classes = (JSONParser, MultiPartParser, FormParser)
    filterset_fields = {"kategori": ["exact", "in"], "status": ["exact", "in"], "tingkat_keparahan": ["exact"], "pelapor": ["exact"]}
    search_fields = ("nomor", "judul", "deskripsi", "lokasi")
    ordering_fields = ("waktu_kejadian", "created_at", "tingkat_keparahan")

    def get_queryset(self):
        qs = Incident.objects.select_related("pelapor", "diverifikasi_oleh").prefetch_related("foto", "log__oleh")
        if not can_view_all(self.request.user):
            qs = qs.filter(pelapor=self.request.user)
        return qs

    def perform_create(self, serializer):
        incident = serializer.save(pelapor=self.request.user)
        after_incident_created(incident)

    def perform_update(self, serializer):
        inc = serializer.instance
        # pelapor hanya boleh mengedit selama belum diverifikasi
        if not is_hse(self.request.user) and inc.status != "DILAPORKAN":
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Laporan sudah diproses HSE, tidak bisa diubah.")
        serializer.save()

    def destroy(self, request, *args, **kwargs):
        if not is_hse(request.user):
            return Response({"detail": "Hanya tim HSE yang boleh menghapus laporan."}, status=403)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"], permission_classes=[IsHSE])
    def verifikasi(self, request, pk=None):
        inc = self.get_object()
        ser = IncidentVerifySerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        dari = inc.status
        if d["status"] == "SELESAI" and dari != "SELESAI":
            inc.bukti_penutupan = wajib_bukti(request, "bukti", "Bukti penutupan",
                                              "Laporan tetap terbuka sampai laporan investigasi / berita acara diunggah.")
        inc.status = d["status"]
        inc.catatan_verifikasi = d.get("catatan", inc.catatan_verifikasi)
        for f in ("tingkat_keparahan", "kategori", "hari_hilang", "akar_masalah"):
            if f in d:
                setattr(inc, f, d[f])
        inc.diverifikasi_oleh = request.user
        inc.diverifikasi_pada = timezone.now()
        inc.save()
        IncidentLog.objects.create(incident=inc, oleh=request.user, dari_status=dari, ke_status=inc.status,
                                   catatan=d.get("catatan", ""))
        notify(
            [inc.pelapor],
            judul=f"Laporan {inc.nomor}: {inc.get_status_display()}",
            pesan=d.get("catatan") or "Status laporan Anda diperbarui oleh tim HSE. Terima kasih sudah melapor!",
            terkait=inc,
        )
        inc = self.get_queryset().get(pk=inc.pk)  # muat ulang agar log terbaru ikut tampil
        return Response(IncidentSerializer(inc, context={"request": request}).data)

    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser, FormParser])
    def foto(self, request, pk=None):
        inc = self.get_object()
        files = request.FILES.getlist("file")
        if not files:
            return Response({"detail": "Kirim minimal 1 file pada field 'file'."}, status=400)
        created = [
            IncidentPhoto.objects.create(incident=inc, file=f, keterangan=request.data.get("keterangan", ""))
            for f in files
        ]
        return Response(IncidentPhotoSerializer(created, many=True, context={"request": request}).data,
                        status=status.HTTP_201_CREATED)
