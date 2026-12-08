from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from django.utils.dateparse import parse_date
from PIL import Image
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.capa.models import CorrectiveAction
from apps.core.permissions import IsHSE, can_view_all, is_hse
from apps.core.viewsets import HSEManagedViewSet
from apps.notifications.services import notify

from .models import CompanyProfile, ControlledDocument, DocumentRevision, P2K3Meeting
from .serializers import CompanyProfileSerializer, ControlledDocumentSerializer, P2K3MeetingSerializer
from .services import kesiapan_smk3, laporan_semester, ringkasan_kepatuhan


class CompanyProfileView(APIView):
    """GET semua user login (untuk kop dokumen). PUT/PATCH hanya tim HSE."""

    def get(self, request):
        return Response(CompanyProfileSerializer(CompanyProfile.get()).data)

    def put(self, request):
        if not is_hse(request.user):
            raise PermissionDenied("Hanya tim HSE yang dapat mengubah profil perusahaan.")
        ser = CompanyProfileSerializer(CompanyProfile.get(), data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    patch = put


LOGO_MAKS_MB = 2
LOGO_FORMAT = {"PNG", "JPEG", "WEBP"}


class CompanyLogoView(APIView):
    """
    /api/profil-perusahaan/logo/   POST multipart field "logo" = unggah/ganti logo kop dokumen
                                   DELETE = hapus logo (kop kembali memakai inisial nama)
    Hanya tim HSE. Format PNG/JPG/WEBP, maksimal 2 MB.
    """

    parser_classes = (MultiPartParser, FormParser)

    def _cek(self, request):
        if not is_hse(request.user):
            raise PermissionDenied("Hanya tim HSE yang dapat mengubah logo perusahaan.")

    def post(self, request):
        self._cek(request)
        f = request.FILES.get("logo")
        if not f:
            raise ValidationError({"logo": "Pilih file gambar logo."})
        if f.size > LOGO_MAKS_MB * 1024 * 1024:
            raise ValidationError({"logo": f"Ukuran logo maksimal {LOGO_MAKS_MB} MB."})
        try:
            img = Image.open(f)
            fmt = img.format
            img.verify()
        except Exception:
            raise ValidationError({"logo": "File bukan gambar yang valid."})
        if fmt not in LOGO_FORMAT:
            raise ValidationError({"logo": "Format logo harus PNG, JPG, atau WEBP."})
        f.seek(0)
        prof = CompanyProfile.get()
        if prof.logo:
            prof.logo.delete(save=False)
        ext = {"PNG": "png", "JPEG": "jpg", "WEBP": "webp"}[fmt]
        prof.logo.save(f"logo-perusahaan.{ext}", f, save=True)
        return Response(CompanyProfileSerializer(prof).data)

    def delete(self, request):
        self._cek(request)
        prof = CompanyProfile.get()
        if prof.logo:
            prof.logo.delete(save=False)
            prof.logo = None
            prof.save()
        return Response(CompanyProfileSerializer(prof).data)


class P2K3MeetingViewSet(HSEManagedViewSet):
    """
    /api/p2k3/                    notulen rapat P2K3
    /api/p2k3/{id}/buat-capa/     ubah keputusan rapat yang punya PIC & tenggat menjadi CAPA
    /api/p2k3/laporan/?tahun=2026&semester=2   data laporan semester ke Disnaker (Permenaker 13/2025)
    """

    serializer_class = P2K3MeetingSerializer
    queryset = P2K3Meeting.objects.all()
    search_fields = ("nomor", "agenda", "pembahasan")
    ordering_fields = ("tanggal",)

    def get_queryset(self):
        if not can_view_all(self.request.user):
            return P2K3Meeting.objects.none()
        return super().get_queryset()

    @action(detail=True, methods=["post"], url_path="buat-capa", permission_classes=[IsHSE])
    def buat_capa(self, request, pk=None):
        rapat = self.get_object()
        User = get_user_model()
        dibuat = 0
        for k in rapat.keputusan:
            if k.get("capa") or not k.get("pic"):
                continue
            pic = User.objects.filter(pk=k["pic"]).first()
            if not pic:
                continue
            tenggat = parse_date(str(k.get("tenggat") or "")) or timezone.localdate() + timedelta(days=14)
            capa = CorrectiveAction.objects.create(
                sumber_tipe="LAINNYA", pic=pic, dibuat_oleh=request.user, tenggat=tenggat,
                judul=f"Keputusan rapat {rapat.nomor}: {k['uraian']}"[:200], tindakan=k["uraian"],
            )
            notify([pic], judul=f"CAPA baru dari rapat P2K3: {capa.nomor}",
                   pesan=f"{capa.tindakan}\nTenggat: {capa.tenggat:%d-%m-%Y}", terkait=capa)
            k["capa"] = str(capa.id)
            k["capa_nomor"] = capa.nomor
            dibuat += 1
        rapat.save(update_fields=["keputusan", "updated_at"])
        return Response({"dibuat": dibuat, "rapat": self.get_serializer(rapat).data})

    @action(detail=False, methods=["get"])
    def laporan(self, request):
        if not can_view_all(request.user):
            raise PermissionDenied()
        today = timezone.localdate()
        tahun = request.query_params.get("tahun") or today.year
        semester = request.query_params.get("semester") or (1 if today.month <= 6 else 2)
        if str(semester) not in ("1", "2"):
            raise ValidationError("semester harus 1 atau 2")
        return Response(laporan_semester(tahun, semester))


def _keadaan(doc):
    return {"revisi": doc.revisi, "tanggal_berlaku": doc.tanggal_berlaku, "tanggal_tinjau": doc.tanggal_tinjau,
            "file": doc.file.name or "", "dicabut": doc.dicabut, "judul": doc.judul, "distribusi": doc.distribusi,
            "pemilik": doc.pemilik}


def _uraian_otomatis(lama, baru):
    fmt = lambda d: d.strftime("%d-%m-%Y") if d else "-"
    bagian = []
    if lama["revisi"] != baru["revisi"]:
        bagian.append(f"revisi {lama['revisi']} -> {baru['revisi']}")
    if lama["tanggal_berlaku"] != baru["tanggal_berlaku"]:
        bagian.append(f"berlaku {fmt(lama['tanggal_berlaku'])} -> {fmt(baru['tanggal_berlaku'])}")
    if lama["tanggal_tinjau"] != baru["tanggal_tinjau"]:
        bagian.append(f"tinjau {fmt(lama['tanggal_tinjau'])} -> {fmt(baru['tanggal_tinjau'])}")
    if lama["file"] != baru["file"]:
        bagian.append("file diganti" if lama["file"] else "file diunggah")
    for k, label in (("judul", "judul"), ("distribusi", "distribusi"), ("pemilik", "pemilik")):
        if lama[k] != baru[k]:
            bagian.append(f"{label} diubah")
    if lama["dicabut"] != baru["dicabut"]:
        bagian.append("dicabut" if baru["dicabut"] else "diberlakukan kembali")
    return ", ".join(bagian).capitalize()


def catat_riwayat(doc, jenis, ringkasan, user):
    # catatan CABUT menyimpan bukti pencabutan; jenis lain menyimpan file dokumen versi saat itu
    berkas = doc.bukti_cabut.name if jenis == "CABUT" and doc.bukti_cabut else (doc.file.name or "")
    return DocumentRevision.objects.create(
        dokumen=doc, jenis=jenis, revisi=doc.revisi, tanggal_berlaku=doc.tanggal_berlaku,
        tanggal_tinjau=doc.tanggal_tinjau, file=berkas, ringkasan=ringkasan, oleh=user)


class ControlledDocumentViewSet(HSEManagedViewSet):
    """
    /api/dokumen-smk3/            daftar induk dokumen (+ riwayat perubahan tiap dokumen)
    /api/dokumen-smk3/kesiapan/   ringkasan per elemen

    Setiap perubahan penting (revisi, tanggal, file, dicabut, judul, distribusi, pemilik) dicatat otomatis
    ke riwayat beserta file versi saat itu. Naik revisi wajib disertai `ringkasan_perubahan`.

    Kirim data + file dalam SATU permintaan multipart. Wajib file:
    - dicabut=true                                   -> `bukti_cabut`
    - revisi naik / tanggal berubah / aktif kembali  -> `file` baru
    """

    serializer_class = ControlledDocumentSerializer
    queryset = ControlledDocument.objects.prefetch_related("riwayat__oleh")

    def perform_create(self, serializer):
        doc = serializer.save()
        # dokumen yang baru didaftarkan tanpa file belum "terbit"; riwayat TERBIT dicatat saat file pertama diunggah
        if doc.file:
            catat_riwayat(doc, "TERBIT", getattr(serializer, "_ringkasan", "") or "Dokumen diterbitkan / didaftarkan",
                          self.request.user)

    def perform_update(self, serializer):
        lama = _keadaan(serializer.instance)
        doc = serializer.save()
        baru = _keadaan(doc)
        berubah = {k for k in baru if baru[k] != lama[k]}
        if not berubah:
            return
        teks = (getattr(serializer, "_ringkasan", "") or "").strip()
        terakhir = doc.riwayat.order_by("-created_at").first()
        # Form web menyimpan data dulu lalu mengunggah file: gabungkan unggahan file ke catatan barusan.
        if berubah == {"file"} and terakhir and terakhir.oleh_id == self.request.user.pk \
                and terakhir.revisi == doc.revisi and timezone.now() - terakhir.created_at < timedelta(minutes=10):
            terakhir.file = baru["file"]
            if "file" not in terakhir.ringkasan.lower():
                terakhir.ringkasan = f"{terakhir.ringkasan}; file diunggah".strip("; ")
            terakhir.save(update_fields=["file", "ringkasan", "updated_at"])
            return
        if "dicabut" in berubah:
            jenis = "CABUT" if doc.dicabut else "AKTIF"
        elif not lama["file"] and baru["file"] and not doc.riwayat.exists():
            jenis = "TERBIT"  # file pertama untuk dokumen yang sebelumnya hanya terdaftar
        elif "revisi" in berubah:
            jenis = "REVISI"
        elif berubah & {"tanggal_berlaku", "tanggal_tinjau"}:
            jenis = "PERPANJANGAN"
        elif berubah == {"file"}:
            jenis = "FILE"
        else:
            jenis = "UBAH"
        otomatis = _uraian_otomatis(lama, baru)
        catat_riwayat(doc, jenis, f"{teks} ({otomatis})" if teks else otomatis, self.request.user)
    filterset_fields = ("jenis", "elemen", "dicabut")
    search_fields = ("kode", "judul", "pemilik", "dasar_hukum")
    ordering_fields = ("elemen", "kode", "tanggal_tinjau")

    @action(detail=False, methods=["get"])
    def kesiapan(self, request):
        return Response(kesiapan_smk3())

    @action(detail=False, methods=["post"], url_path="isi-standar")
    def isi_standar(self, request):
        """POST (HSE) - tambahkan daftar dokumen standar SMK3 yang belum ada (tidak menimpa yang sudah ada)."""
        from .dokumen_standar import isi_dokumen_standar
        dibuat, dilewati = isi_dokumen_standar()
        return Response({"dibuat": dibuat, "dilewati": dilewati})


class KepatuhanView(APIView):
    """GET /api/dashboard/kepatuhan/ - angka jatuh tempo untuk dashboard."""

    def get(self, request):
        if not can_view_all(request.user):
            raise PermissionDenied()
        return Response(ringkasan_kepatuhan())
