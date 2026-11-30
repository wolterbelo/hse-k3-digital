from rest_framework import serializers, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsHSEOrReadOnly, can_view_all

from .models import ManHours
from .stats import build_summary


class DashboardSummaryView(APIView):
    """GET /api/dashboard/summary/?tahun=2026 - untuk Manajemen, Audit & tim HSE."""

    def get(self, request):
        if not can_view_all(request.user):
            return Response({"detail": "Dashboard hanya untuk HSE / Pengawas / Manajemen."}, status=403)
        return Response(build_summary(request.query_params.get("tahun")))


class ManHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = ManHours
        fields = ("id", "periode", "jumlah_pekerja", "total_jam", "catatan")


class ManHoursViewSet(viewsets.ModelViewSet):
    serializer_class = ManHoursSerializer
    permission_classes = [IsHSEOrReadOnly]
    queryset = ManHours.objects.all()
