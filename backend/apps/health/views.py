from rest_framework.permissions import BasePermission, SAFE_METHODS

from apps.core.permissions import ADMIN, HSE_OFFICER, role_of
from apps.core.viewsets import HSEManagedViewSet

from .models import MedicalCheckup, WorkEnvMeasurement
from .serializers import MedicalCheckupSerializer, WorkEnvMeasurementSerializer

MEDIS_ROLES = (HSE_OFFICER, ADMIN)


class IsMedisOrOwnReadOnly(BasePermission):
    """Data MCU bersifat rahasia: kelola oleh HSE Officer / Admin; pekerja hanya membaca miliknya."""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.method in SAFE_METHODS or role_of(request.user) in MEDIS_ROLES


class MedicalCheckupViewSet(HSEManagedViewSet):
    """
    /api/mcu/ - Pengawas & Manajemen TIDAK melihat data individu (hanya angka agregat di dashboard).
    """

    serializer_class = MedicalCheckupSerializer
    permission_classes = [IsMedisOrOwnReadOnly]
    filterset_fields = ("jenis", "kelaikan", "pekerja")
    search_fields = ("pekerja__first_name", "pekerja__last_name", "pekerja__username", "pemeriksa")
    ordering_fields = ("tanggal", "berlaku_sampai")

    def get_queryset(self):
        qs = MedicalCheckup.objects.select_related("pekerja")
        if role_of(self.request.user) in MEDIS_ROLES:
            return qs
        return qs.filter(pekerja=self.request.user)


class WorkEnvMeasurementViewSet(HSEManagedViewSet):
    serializer_class = WorkEnvMeasurementSerializer
    queryset = WorkEnvMeasurement.objects.all()
    filterset_fields = ("faktor", "lokasi")
    search_fields = ("nomor", "lokasi", "parameter", "no_laporan")
    ordering_fields = ("tanggal",)
