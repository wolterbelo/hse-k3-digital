from datetime import timedelta

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.core.bukti import wajib_bukti
from apps.core.permissions import IsHSE, can_view_all, is_hse
from apps.notifications.services import notify

from . import pelaporan as lapor
from .models import Incident, IncidentLog, IncidentPhoto
from .serializers import (AturPelaporanSerializer, IncidentPhotoSerializer, IncidentSerializer,
                          IncidentVerifySerializer, PelaporanSerializer)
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
        if inc.status == "SELESAI" and dari != "SELESAI" and not lapor.ringkasan(inc)["tahap1_lengkap"]:
            raise ValidationError({"detail": (
                "Laporan belum bisa ditutup: pelaporan Tahap I ke Disnaker / BPJS Ketenagakerjaan belum dicatat "
                "dengan bukti. Lengkapi di bagian Pelaporan ke Instansi, atau atur pengecualian dengan alasan.")})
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

    @action(detail=True, methods=["post"], permission_classes=[IsHSE],
            parser_classes=[MultiPartParser, FormParser, JSONParser])
    def pelaporan(self, request, pk=None):
        """
        Catat satu langkah pelaporan ke instansi. WAJIB file "bukti":
        DISNAKER = tanda terima / scan Bentuk 3 KK2 A, BPJS_1 = Formulir 3 KK1, DOKTER = Formulir 3b,
        BPJS_2 = laporan Tahap II.
        """
        inc = self.get_object()
        ser = PelaporanSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        kunci = d["langkah"]
        label, f_pada, f_bukti = lapor.LANGKAH[kunci]
        r = lapor.ringkasan(inc)
        if kunci == "DISNAKER" and not r["wajib_lapor"]:
            raise ValidationError({"langkah": "Insiden ini tidak ditandai wajib lapor Disnaker."})
        if kunci != "DISNAKER" and not r["klaim_bpjs"]:
            raise ValidationError({"langkah": "Insiden ini tidak ditandai perlu laporan BPJS / klaim JKK."})
        if kunci == "BPJS_2" and not inc.surat_dokter_pada:
            raise ValidationError({"langkah": "Tahap II baru bisa dicatat setelah surat keterangan dokter diunggah."})
        if kunci == "DOKTER" and not d.get("kondisi_akhir"):
            raise ValidationError({"kondisi_akhir": "Pilih kondisi akhir korban sesuai surat keterangan dokter."})
        waktu = d.get("waktu") or timezone.now()
        if waktu > timezone.now() + timedelta(minutes=5):
            raise ValidationError({"waktu": "Waktu tidak boleh di masa depan."})
        if inc.waktu_kejadian and waktu < inc.waktu_kejadian:
            raise ValidationError({"waktu": "Waktu tidak boleh sebelum waktu kejadian."})
        setattr(inc, f_bukti, wajib_bukti(request, "bukti", f"Bukti {label}"))
        setattr(inc, f_pada, waktu)
        if kunci == "DOKTER":
            inc.kondisi_akhir = d["kondisi_akhir"]
        inc.save()
        batas = {"DISNAKER": r["batas_tahap1"], "BPJS_1": r["batas_tahap1"], "BPJS_2": r["batas_tahap2"]}.get(kunci)
        telat = " (MELEWATI batas 2x24 jam)" if batas and waktu > batas else ""
        IncidentLog.objects.create(incident=inc, oleh=request.user, dari_status=inc.status, ke_status=inc.status,
                                   catatan=f"{label} dicatat {timezone.localtime(waktu):%d-%m-%Y %H:%M}{telat}"
                                           + (f". {d['catatan']}" if d.get("catatan") else ""))
        inc = self.get_queryset().get(pk=inc.pk)
        return Response(IncidentSerializer(inc, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="atur-pelaporan", permission_classes=[IsHSE])
    def atur_pelaporan(self, request, pk=None):
        """Pengecualian wajib lapor / klaim BPJS (alasan wajib bila dikecualikan) dan daftar periksa klaim."""
        inc = self.get_object()
        ser = AturPelaporanSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        catatan = []
        for f_in, f_model, nama in (("wajib_lapor", "wajib_lapor_atur", "Wajib lapor Disnaker"),
                                    ("klaim_bpjs", "klaim_bpjs_atur", "Laporan BPJS / klaim JKK")):
            if f_in in d:
                setattr(inc, f_model, d[f_in])
                catatan.append(f"{nama}: {'ikut kategori' if d[f_in] is None else ('ya' if d[f_in] else 'TIDAK')}")
        dikecualikan = (inc.wajib_lapor_atur is False and inc.kategori in lapor.KATEGORI_WAJIB_LAPOR) or \
                       (inc.klaim_bpjs_atur is False and inc.kategori in lapor.KATEGORI_KLAIM_BPJS)
        if "alasan" in d:
            inc.alasan_pengaturan_lapor = d["alasan"]
        if dikecualikan and not inc.alasan_pengaturan_lapor.strip():
            raise ValidationError({"alasan": "Tuliskan alasan mengapa kejadian ini dikecualikan dari kewajiban lapor."})
        if "kelengkapan" in d:
            sah = {k for k, _ in lapor.KELENGKAPAN}
            inc.kelengkapan_klaim = {k: v for k, v in {**(inc.kelengkapan_klaim or {}), **d["kelengkapan"]}.items() if k in sah}
        inc.save()
        if catatan:
            IncidentLog.objects.create(incident=inc, oleh=request.user, dari_status=inc.status, ke_status=inc.status,
                                       catatan="Pengaturan pelaporan: " + "; ".join(catatan)
                                               + (f". Alasan: {inc.alasan_pengaturan_lapor}" if inc.alasan_pengaturan_lapor else ""))
        inc = self.get_queryset().get(pk=inc.pk)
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
