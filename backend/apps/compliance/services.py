"""
Ringkasan data untuk:
- laporan pelaksanaan P2K3 per semester (format lampiran Permenaker No. 13 Tahun 2025: bagian A-E)
- kesiapan dokumen SMK3 per elemen (PP 50/2012)
- ringkasan kepatuhan untuk dashboard (sertifikat, MCU, APD, limbah, dokumen yang jatuh tempo)
"""
from datetime import date, timedelta

from django.db.models import Avg, Count, Q, Sum
from django.utils import timezone

from apps.accounts.models import Sertifikasi
from apps.capa.models import CorrectiveAction
from apps.dashboard.models import ManHours
from apps.emergency.models import EmergencyDrill
from apps.environment.services import neraca
from apps.health.models import MedicalCheckup, WorkEnvMeasurement
from apps.incidents.models import Incident
from apps.inspections.models import Inspection
from apps.ppe.models import ApdIssue
from apps.risk.models import Hiradc, Jsa
from apps.training.models import ToolboxMeeting, Training

from .models import ELEMEN_SMK3, CompanyProfile, ControlledDocument, P2K3Meeting


def periode_semester(tahun, semester):
    tahun, semester = int(tahun), int(semester)
    if semester == 1:
        return date(tahun, 1, 1), date(tahun, 6, 30)
    return date(tahun, 7, 1), date(tahun, 12, 31)


def _rate(n, jam):
    return round(n * 1_000_000 / jam, 2) if jam else None


def laporan_semester(tahun, semester):
    awal, akhir = periode_semester(tahun, semester)
    prof = CompanyProfile.get()

    inc = Incident.objects.filter(waktu_kejadian__date__range=(awal, akhir)).exclude(status="DITOLAK")
    per_kategori = {k: 0 for k, _ in Incident.KATEGORI}
    for row in inc.values("kategori").annotate(n=Count("id")):
        per_kategori[row["kategori"]] = row["n"]
    jam = ManHours.objects.filter(periode__range=(awal, akhir)).aggregate(s=Sum("total_jam"))["s"] or 0
    lti = per_kategori["LTI"] + per_kategori["FATALITY"]
    hari_hilang = inc.aggregate(s=Sum("hari_hilang"))["s"] or 0

    insp = Inspection.objects.filter(tanggal__date__range=(awal, akhir))
    trn = Training.objects.filter(tanggal__range=(awal, akhir)).prefetch_related("peserta")
    trn_rows = []
    for t in trn:
        n = sum(1 for p in t.peserta.all() if p.hadir)
        trn_rows.append({"nomor": t.nomor, "tanggal": t.tanggal, "judul": t.judul, "jenis": t.get_jenis_display(),
                         "peserta": n, "jam_orang": float(t.durasi_jam) * n})
    tbm = ToolboxMeeting.objects.filter(waktu__date__range=(awal, akhir))
    lk = WorkEnvMeasurement.objects.filter(tanggal__range=(awal, akhir))
    mcu = MedicalCheckup.objects.filter(tanggal__range=(awal, akhir))
    capa = CorrectiveAction.objects.filter(created_at__date__range=(awal, akhir))
    rapat = P2K3Meeting.objects.filter(tanggal__date__range=(awal, akhir))

    return {
        "periode": {"tahun": int(tahun), "semester": int(semester), "awal": awal, "akhir": akhir},
        "perusahaan": {
            "nama": prof.nama, "alamat": prof.alamat, "telepon": prof.telepon, "email": prof.email,
            "nib": prof.nib, "kbli": prof.kbli, "tk_l": prof.jumlah_tenaga_kerja_l,
            "tk_p": prof.jumlah_tenaga_kerja_p, "tk_total": prof.jumlah_tenaga_kerja,
            "bpjs": prof.no_bpjs_ketenagakerjaan, "no_sk_p2k3": prof.no_sk_p2k3,
            "tanggal_sk_p2k3": prof.tanggal_sk_p2k3, "pimpinan": prof.pimpinan, "ahli_k3": prof.ahli_k3,
            "anggota_p2k3": prof.anggota_p2k3, "disnaker_tujuan": prof.disnaker_tujuan,
        },
        "data_k3": {
            "sertifikat_aktif": [
                {"nama": s.nama, "pemilik": s.user.nama, "nomor": s.nomor, "berlaku_sampai": s.berlaku_sampai}
                for s in Sertifikasi.objects.select_related("user") if s.status in ("AKTIF", "SEGERA_KADALUARSA",
                                                                                    "SEUMUR_HIDUP")
            ],
            "izin_peralatan": [
                {"kode": d.kode, "judul": d.judul, "tanggal_tinjau": d.tanggal_tinjau, "status": d.status}
                for d in ControlledDocument.objects.filter(jenis="IZIN", dicabut=False)
            ],
            "kecelakaan_per_kategori": per_kategori,
            "jam_kerja": jam, "lti": lti, "hari_hilang": hari_hilang,
            "ltifr": _rate(lti, jam), "severity_rate": _rate(hari_hilang, jam),
        },
        "kegiatan": {
            "rapat_p2k3": [{"nomor": r.nomor, "tanggal": r.tanggal, "agenda": r.agenda} for r in rapat],
            "kebijakan_k3": bool(prof.kebijakan_k3) or ControlledDocument.objects.filter(
                jenis="KEBIJAKAN", dicabut=False).exclude(file="").exists(),
            "rencana_k3": [{"kode": d.kode, "judul": d.judul} for d in
                           ControlledDocument.objects.filter(jenis="RENCANA", dicabut=False).exclude(file="")],
            "inspeksi": {"jumlah": insp.count(), "rata_skor": round(insp.aggregate(a=Avg("skor"))["a"] or 0, 1)},
            "pengukuran_lingkungan": {
                "jumlah": lk.count(), "tidak_memenuhi": sum(1 for m in lk if not m.memenuhi),
            },
            "pelatihan": trn_rows,
            "toolbox": {"jumlah": tbm.count(),
                        "peserta": sum(m.peserta.count() for m in tbm)},
            "hiradc": {"dokumen": Hiradc.objects.filter(status="DISETUJUI").count(),
                       "jsa": Jsa.objects.filter(tanggal__range=(awal, akhir)).count()},
            "mcu": {k: mcu.filter(kelaikan=k).count() for k, _ in MedicalCheckup.KELAIKAN},
            "drill": [{"nomor": d.nomor, "tanggal": d.tanggal, "jenis": d.get_jenis_display(),
                       "peserta": d.jumlah_peserta, "hasil": d.get_hasil_display()}
                      for d in EmergencyDrill.objects.filter(tanggal__range=(awal, akhir))],
            "capa": {"dibuat": capa.count(),
                     "selesai": capa.filter(status="TERVERIFIKASI").count()},
            "apd_diserahkan": ApdIssue.objects.filter(tanggal_serah__range=(awal, akhir)).aggregate(
                s=Sum("jumlah"))["s"] or 0,
            "limbah_b3": neraca(akhir),
        },
    }


def kesiapan_smk3():
    docs = list(ControlledDocument.objects.filter(dicabut=False))
    hasil = []
    for no, nama in ELEMEN_SMK3:
        d = [x for x in docs if x.elemen == no]
        hasil.append({
            "elemen": no, "nama": nama, "jumlah": len(d),
            "berlaku": sum(1 for x in d if x.status == "BERLAKU"),
            "belum_ada": sum(1 for x in d if x.status == "BELUM_ADA"),
            "perlu_tinjau": sum(1 for x in d if x.status in ("SEGERA_TINJAU", "LEWAT_TINJAU")),
        })
    return hasil


def ringkasan_kepatuhan():
    today = timezone.localdate()
    h30 = today + timedelta(days=30)
    h60 = today + timedelta(days=60)
    awal_bulan = today.replace(day=1)

    # MCU: ambil pemeriksaan TERAKHIR per pekerja
    mcu_terakhir = {}
    for m in MedicalCheckup.objects.order_by("pekerja_id", "-tanggal"):
        mcu_terakhir.setdefault(m.pekerja_id, m)
    mcu_list = list(mcu_terakhir.values())

    # APD: item terbaru per (penerima, nama_item)
    apd_terakhir = {}
    for a in ApdIssue.objects.order_by("penerima_id", "nama_item", "-tanggal_serah"):
        apd_terakhir.setdefault((a.penerima_id, a.nama_item.lower()), a)

    limbah = neraca()
    hira = Hiradc.objects.all()
    risiko_tinggi = sum(h.ringkasan.get("TINGGI", 0) + h.ringkasan.get("EKSTREM", 0) for h in hira)
    last_drill = EmergencyDrill.objects.order_by("-tanggal").first()

    return {
        "sertifikat_kadaluarsa": Sertifikasi.objects.filter(berlaku_sampai__lt=today).count(),
        "sertifikat_segera": Sertifikasi.objects.filter(berlaku_sampai__range=(today, h60)).count(),
        "mcu_terlewat": sum(1 for m in mcu_list if m.berlaku_sampai and m.berlaku_sampai < today),
        "mcu_segera": sum(1 for m in mcu_list if m.berlaku_sampai and today <= m.berlaku_sampai <= h30),
        "mcu_tidak_laik": sum(1 for m in mcu_list if m.kelaikan in ("UNFIT", "UNFIT_SEMENTARA")),
        "apd_jatuh_tempo": sum(1 for a in apd_terakhir.values() if a.status_ganti == "JATUH_TEMPO"),
        "apd_belum_diterima": ApdIssue.objects.filter(diterima_pada__isnull=True).count(),
        "limbah_melewati": sum(1 for x in limbah if x["status"] == "MELEWATI"),
        "limbah_segera": sum(1 for x in limbah if x["status"] == "SEGERA"),
        "dokumen_perlu_tinjau": sum(1 for d in ControlledDocument.objects.filter(dicabut=False)
                                    if d.status in ("SEGERA_TINJAU", "LEWAT_TINJAU")),
        "hiradc_risiko_tinggi": risiko_tinggi,
        "hiradc_draft": hira.filter(status="DRAFT").count(),
        "toolbox_bulan_ini": ToolboxMeeting.objects.filter(waktu__date__gte=awal_bulan).count(),
        "pelatihan_jam_orang_bulan_ini": sum(
            float(t.durasi_jam) * sum(1 for p in t.peserta.all() if p.hadir)
            for t in Training.objects.filter(tanggal__gte=awal_bulan).prefetch_related("peserta")
        ),
        "lingkungan_tidak_memenuhi": sum(1 for m in WorkEnvMeasurement.objects.filter(
            tanggal__gte=today - timedelta(days=365)) if not m.memenuhi),
        "drill_terakhir": last_drill.tanggal if last_drill else None,
        "rapat_p2k3_terakhir": P2K3Meeting.objects.order_by("-tanggal").values_list("tanggal", flat=True).first(),
    }
