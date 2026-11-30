from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.bukti import wajib_bukti
from apps.core.permissions import ADMIN, HSE_OFFICER, is_hse, role_of
from apps.core.viewsets import HSEManagedViewSet
from apps.notifications.services import notify, users_by_role

from .models import HIERARKI, KEPARAHAN, PELUANG, RISK_LEVELS, Hiradc, Jsa
from .serializers import HiradcSerializer, JsaSerializer


def notify_jsa_baru(jsa):
    """JSA baru dari selain HSE Officer/Admin -> kabari HSE Officer untuk diperiksa & disetujui."""
    pembuat = jsa.dibuat_oleh
    if pembuat is None or role_of(pembuat) in (HSE_OFFICER, ADMIN):
        return
    nama = getattr(pembuat, "nama", "") or pembuat.get_username()
    notify(users_by_role(HSE_OFFICER), judul=f"JSA baru menunggu persetujuan: {jsa.nomor}",
           pesan=f"{jsa.pekerjaan} di {jsa.lokasi or '-'} ({jsa.tanggal:%d-%m-%Y}), dibuat oleh {nama}.",
           terkait=jsa)


class _ApproveMixin:
    """
    POST {id}/setujui/ (multipart) - hanya HSE Officer / Admin, WAJIB file "bukti" = scan lembar
    yang sudah ditandatangani. Mengubah isi setelah disetujui = kembali DRAFT (scan lama dilepas,
    karena tidak lagi sesuai isi; setujui ulang dengan scan baru).
    """

    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser, FormParser, JSONParser])
    def setujui(self, request, pk=None):
        if role_of(request.user) not in (HSE_OFFICER, ADMIN):
            raise PermissionDenied("Hanya HSE Officer yang dapat menyetujui.")
        obj = self.get_object()
        obj.bukti_persetujuan = wajib_bukti(request, "bukti", "Scan lembar bertanda tangan",
                                            "Status tetap DRAFT sampai scan yang ditandatangani diunggah.")
        obj.status = "DISETUJUI"
        obj.disetujui_oleh = request.user
        obj.disetujui_pada = timezone.now()
        obj.save()
        return Response(self.get_serializer(obj).data)

    def perform_update(self, serializer):
        serializer.save(status="DRAFT", disetujui_oleh=None, disetujui_pada=None, bukti_persetujuan=None)


class HiradcViewSet(_ApproveMixin, HSEManagedViewSet):
    """/api/hiradc/  - daftar & form HIRADC.  GET /api/hiradc/matriks/ = definisi matriks risiko."""

    serializer_class = HiradcSerializer
    queryset = Hiradc.objects.select_related("dibuat_oleh", "disetujui_oleh")
    filterset_fields = ("status", "departemen")
    search_fields = ("nomor", "judul", "area", "departemen")
    ordering_fields = ("tanggal", "created_at")

    @action(detail=False, methods=["get"])
    def matriks(self, request):
        return Response({
            "peluang": PELUANG, "keparahan": KEPARAHAN, "hierarki": HIERARKI,
            "tingkat": [{"maks": m, "kode": k, "label": l} for m, k, l in RISK_LEVELS],
        })


class JsaViewSet(_ApproveMixin, HSEManagedViewSet):
    """
    /api/jsa/ - Job Safety Analysis.

    Siapa boleh apa:
    - SEMUA pengguna yang punya akun (koordinator, foreman, pekerja, pengawas, dll.) boleh MEMBUAT JSA.
      JSA baru selalu berstatus DRAFT dan HSE Officer mendapat notifikasi untuk memeriksanya.
    - Pembuat boleh MENGUBAH / MENGHAPUS JSA miliknya selama masih DRAFT.
    - Tim HSE (Pengawas, HSE Officer, Admin) boleh mengubah semua JSA; mengubah JSA yang sudah
      disetujui mengembalikannya ke DRAFT.
    - Hanya HSE Officer / Admin yang boleh MENYETUJUI.
    """

    serializer_class = JsaSerializer
    queryset = Jsa.objects.select_related("ptw", "dibuat_oleh", "disetujui_oleh")
    filterset_fields = ("status", "ptw", "dibuat_oleh")
    search_fields = ("nomor", "pekerjaan", "lokasi")
    ordering_fields = ("tanggal", "created_at")
    permission_classes = [IsAuthenticated]

    def _cek_boleh_ubah(self, jsa):
        user = self.request.user
        if is_hse(user):
            return
        if jsa.dibuat_oleh_id != user.pk:
            raise PermissionDenied("Hanya pembuat JSA atau tim HSE yang boleh mengubah JSA ini.")
        if jsa.status != "DRAFT":
            raise PermissionDenied("JSA sudah disetujui. Minta HSE Officer bila perlu diubah.")

    def perform_create(self, serializer):
        notify_jsa_baru(serializer.save(dibuat_oleh=self.request.user))

    def perform_update(self, serializer):
        self._cek_boleh_ubah(serializer.instance)
        super().perform_update(serializer)

    def perform_destroy(self, instance):
        self._cek_boleh_ubah(instance)
        instance.delete()
