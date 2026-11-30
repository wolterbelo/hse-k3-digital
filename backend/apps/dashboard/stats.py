"""
Perhitungan statistik K3 untuk dashboard manajemen & audit.

Rumus (basis 1.000.000 jam kerja orang):
  LTIFR (Frequency Rate) = jumlah LTI x 1.000.000 / total jam kerja
  SR    (Severity Rate)  = jumlah hari hilang x 1.000.000 / total jam kerja
  TRIFR                  = (Medical + LTI + Fatal) x 1.000.000 / total jam kerja
"""
from datetime import timedelta

from django.db.models import Avg, Count, Sum
from django.db.models.functions import ExtractMonth
from django.utils import timezone

from apps.accounts.models import Sertifikasi
from apps.capa.models import CorrectiveAction
from apps.emergency.models import SOSAlert
from apps.incidents.models import Incident
from apps.inspections.models import Inspection
from apps.ptw.models import PermitToWork

from .models import ManHours

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
LTI_KATEGORI = ("LTI", "FATALITY")
RECORDABLE = ("MEDICAL", "LTI", "FATALITY")
LAPORAN_BAHAYA = ("UNSAFE_ACT", "UNSAFE_CONDITION", "NEAR_MISS")


def _rate(n, jam):
    return round(n * 1_000_000 / jam, 2) if jam else None


def build_summary(year=None):
    now = timezone.localtime()
    today = now.date()
    year = int(year or today.year)

    inc = Incident.objects.filter(waktu_kejadian__year=year).exclude(status="DITOLAK")
    jam = ManHours.objects.filter(periode__year=year).aggregate(s=Sum("total_jam"))["s"] or 0
    lti = inc.filter(kategori__in=LTI_KATEGORI).count()
    recordable = inc.filter(kategori__in=RECORDABLE).count()
    hari_hilang = inc.aggregate(s=Sum("hari_hilang"))["s"] or 0

    last_lti = (Incident.objects.filter(kategori__in=LTI_KATEGORI).exclude(status="DITOLAK")
                .order_by("-waktu_kejadian").values_list("waktu_kejadian", flat=True).first())
    hari_tanpa_lti = (today - timezone.localtime(last_lti).date()).days if last_lti else None

    # ---- tren bulanan ----
    tren = [{"bulan": b, "laporan_bahaya": 0, "cedera": 0, "lainnya": 0, "skor_inspeksi": None} for b in BULAN]
    for row in inc.annotate(m=ExtractMonth("waktu_kejadian")).values("m", "kategori").annotate(n=Count("id")):
        slot = tren[row["m"] - 1]
        if row["kategori"] in LAPORAN_BAHAYA:
            slot["laporan_bahaya"] += row["n"]
        elif row["kategori"] in Incident.KATEGORI_CEDERA:
            slot["cedera"] += row["n"]
        else:
            slot["lainnya"] += row["n"]
    insp_year = Inspection.objects.filter(tanggal__year=year)
    for row in insp_year.annotate(m=ExtractMonth("tanggal")).values("m").annotate(avg=Avg("skor")):
        tren[row["m"] - 1]["skor_inspeksi"] = round(float(row["avg"]), 1)

    kategori_label = dict(Incident.KATEGORI)
    per_kategori = [
        {"kategori": r["kategori"], "label": kategori_label.get(r["kategori"], r["kategori"]), "jumlah": r["n"]}
        for r in inc.values("kategori").annotate(n=Count("id")).order_by("-n")
    ]
    per_status = {r["status"]: r["n"] for r in Incident.objects.filter(waktu_kejadian__year=year)
                  .values("status").annotate(n=Count("id"))}
    top_lokasi = [{"lokasi": r["lokasi"] or "-", "jumlah": r["n"]}
                  for r in inc.values("lokasi").annotate(n=Count("id")).order_by("-n")[:5]]

    # ---- CAPA ----
    capa = CorrectiveAction.objects.filter(created_at__year=year)
    capa_status = {r["status"]: r["n"] for r in capa.values("status").annotate(n=Count("id"))}
    capa_total = sum(capa_status.values())
    capa_closed = capa_status.get("TERVERIFIKASI", 0)
    capa_terlambat = CorrectiveAction.objects.filter(status__in=["TERBUKA", "PROSES"], tenggat__lt=today).count()

    # ---- PTW ----
    ptw = PermitToWork.objects
    jenis_label = dict(PermitToWork.JENIS)
    ptw_per_jenis = [{"jenis": r["jenis_pekerjaan"], "label": jenis_label[r["jenis_pekerjaan"]], "jumlah": r["n"]}
                     for r in ptw.filter(mulai__year=year).values("jenis_pekerjaan").annotate(n=Count("id"))
                     .order_by("-n")]

    # ---- SOS ----
    sos_year = SOSAlert.objects.filter(created_at__year=year)
    respon = [s.waktu_respon_detik for s in sos_year.exclude(ditangani_pada=None).only("created_at", "ditangani_pada")]

    skor_30 = Inspection.objects.filter(tanggal__gte=now - timedelta(days=30)).aggregate(a=Avg("skor"))["a"]

    terbaru = list(
        Incident.objects.select_related("pelapor").order_by("-waktu_kejadian")[:6]
        .values("id", "nomor", "judul", "kategori", "tingkat_keparahan", "status", "lokasi", "waktu_kejadian")
    )

    return {
        "tahun": year,
        "kpi": {
            "total_laporan": inc.count(),
            "laporan_bahaya": inc.filter(kategori__in=LAPORAN_BAHAYA).count(),
            "near_miss": inc.filter(kategori="NEAR_MISS").count(),
            "lti": lti,
            "recordable": recordable,
            "hari_hilang": hari_hilang,
            "hari_tanpa_lti": hari_tanpa_lti,
            "jam_kerja": jam,
            "ltifr": _rate(lti, jam),
            "severity_rate": _rate(hari_hilang, jam),
            "trifr": _rate(recordable, jam),
            "ptw_aktif": ptw.filter(status="AKTIF").count(),
            "ptw_menunggu": ptw.filter(status__in=["DIAJUKAN", "DISETUJUI_PENGAWAS"]).count(),
            "inspeksi_tahun_ini": insp_year.count(),
            "skor_inspeksi_30_hari": round(float(skor_30), 1) if skor_30 is not None else None,
            "capa_terbuka": capa_status.get("TERBUKA", 0) + capa_status.get("PROSES", 0),
            "capa_terlambat": capa_terlambat,
            "capa_close_rate": round(capa_closed * 100 / capa_total, 1) if capa_total else None,
            "sos_aktif": SOSAlert.objects.filter(status__in=["AKTIF", "DITANGANI"]).count(),
            "sos_tahun_ini": sos_year.count(),
            "rata_respon_sos_detik": round(sum(respon) / len(respon)) if respon else None,
            "sertifikasi_akan_habis": Sertifikasi.objects.filter(
                berlaku_sampai__range=(today, today + timedelta(days=60))).count(),
        },
        "tren_bulanan": tren,
        "per_kategori": per_kategori,
        "per_status": per_status,
        "top_lokasi": top_lokasi,
        "capa_status": capa_status,
        "ptw_per_jenis": ptw_per_jenis,
        "insiden_terbaru": terbaru,
    }
