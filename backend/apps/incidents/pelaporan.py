"""
Pelacakan kewajiban pelaporan kecelakaan ke instansi.

Dasar:
- Permenaker No. 03/MEN/1998: setiap kecelakaan (kecelakaan kerja, PAK, kebakaran/peledakan/bahaya
  pembuangan limbah, kejadian berbahaya lain) dilaporkan tertulis ke Disnaker <= 2x24 jam (Bentuk 3 KK2 A).
- Permenaker No. 5/2021 jo. No. 1/2025: laporan Tahap I ke BPJS Ketenagakerjaan & Disnaker <= 2x24 jam
  (Formulir 3 KK1); Tahap II <= 2x24 jam setelah surat keterangan dokter (sembuh/cacat/meninggal).

Setiap langkah dianggap selesai hanya bila bukti (scan tanda terima / formulir) diunggah.
"""
from datetime import timedelta

from django.utils import timezone

BATAS = timedelta(hours=48)

# kategori yang menurut Permenaker 03/1998 wajib dilaporkan ke Disnaker
KATEGORI_WAJIB_LAPOR = {"FIRST_AID", "MEDICAL", "LTI", "FATALITY", "FIRE", "ENVIRONMENT"}
# kategori yang umumnya diklaimkan ke BPJS (korban butuh perawatan medis / hilang hari kerja / meninggal)
KATEGORI_KLAIM_BPJS = {"MEDICAL", "LTI", "FATALITY"}

LANGKAH = {
    "DISNAKER": ("Laporan ke Disnaker (Bentuk 3 KK2 A)", "lapor_disnaker_pada", "bukti_lapor_disnaker"),
    "BPJS_1": ("Laporan BPJS Tahap I (Formulir 3 KK1)", "bpjs_tahap1_pada", "bukti_bpjs_tahap1"),
    "DOKTER": ("Surat keterangan dokter (Formulir 3b)", "surat_dokter_pada", "bukti_surat_dokter"),
    "BPJS_2": ("Laporan BPJS Tahap II", "bpjs_tahap2_pada", "bukti_bpjs_tahap2"),
}

# daftar periksa kelengkapan klaim JKK (Tahap I & II)
KELENGKAPAN = [
    ("ktp_kartu", "Fotokopi KTP & kartu peserta BPJS Ketenagakerjaan korban"),
    ("absensi", "Bukti absensi / surat tugas pada hari kejadian"),
    ("kronologi", "Kronologi kejadian diketahui minimal 2 orang saksi"),
    ("polisi", "Laporan polisi (khusus kecelakaan lalu lintas)"),
    ("kuitansi", "Kuitansi biaya pengobatan & pengangkutan (bila reimbursement)"),
    ("istirahat_upah", "Surat keterangan istirahat & slip upah terakhir (bila STMB)"),
    ("kematian_waris", "Surat kematian & keterangan ahli waris (bila meninggal)"),
]


def wajib_lapor(inc):
    if inc.status == "DITOLAK":  # laporan tidak valid -> tidak ada kewajiban lapor
        return False
    if inc.wajib_lapor_atur is not None:
        return inc.wajib_lapor_atur
    return inc.kategori in KATEGORI_WAJIB_LAPOR


def klaim_bpjs(inc):
    if inc.status == "DITOLAK":
        return False
    if inc.klaim_bpjs_atur is not None:
        return inc.klaim_bpjs_atur
    return inc.kategori in KATEGORI_KLAIM_BPJS


def _langkah(inc, kunci, perlu, batas, sekarang):
    label, f_pada, f_bukti = LANGKAH[kunci]
    pada = getattr(inc, f_pada)
    bukti = getattr(inc, f_bukti)
    if not perlu:
        status = "TIDAK_PERLU"
    elif pada:
        status = "TERLAMBAT_SELESAI" if batas and pada > batas else "SELESAI"
    elif batas is None:
        status = "MENUNGGU"  # mis. Tahap II menunggu surat dokter
    else:
        status = "TERLAMBAT" if sekarang > batas else "BERJALAN"
    return {"kunci": kunci, "label": label, "status": status, "batas": batas, "pada": pada,
            "sisa_jam": round((batas - sekarang).total_seconds() / 3600, 1) if batas and not pada and perlu else None,
            "bukti": bukti.name if bukti else ""}


def ringkasan(inc, sekarang=None):
    """Status semua langkah pelaporan untuk ditampilkan di web / dipakai pengingat."""
    sekarang = sekarang or timezone.now()
    wl, kb = wajib_lapor(inc), klaim_bpjs(inc)
    batas1 = inc.waktu_kejadian + BATAS if inc.waktu_kejadian else None
    batas2 = inc.surat_dokter_pada + BATAS if inc.surat_dokter_pada else None
    langkah = [
        _langkah(inc, "DISNAKER", wl, batas1, sekarang),
        _langkah(inc, "BPJS_1", kb, batas1, sekarang),
        _langkah(inc, "DOKTER", kb, None, sekarang),
        _langkah(inc, "BPJS_2", kb, batas2, sekarang),
    ]
    if langkah[2]["status"] == "MENUNGGU":
        langkah[2]["status"] = "SELESAI" if inc.surat_dokter_pada else "MENUNGGU"
    tahap1_lengkap = all(x["status"] in ("SELESAI", "TERLAMBAT_SELESAI", "TIDAK_PERLU") for x in langkah[:2])
    terlambat = any(x["status"] in ("TERLAMBAT", "TERLAMBAT_SELESAI") for x in langkah)
    berjalan = [x for x in langkah if x["status"] in ("BERJALAN", "TERLAMBAT")]
    return {
        "wajib_lapor": wl, "klaim_bpjs": kb,
        "diatur_hse": inc.wajib_lapor_atur is not None or inc.klaim_bpjs_atur is not None,
        "alasan_pengaturan": inc.alasan_pengaturan_lapor,
        "batas_tahap1": batas1, "batas_tahap2": batas2,
        "tahap1_lengkap": tahap1_lengkap, "ada_terlambat": terlambat,
        "perlu_tindakan": bool(berjalan),
        "sisa_jam_terdekat": min((x["sisa_jam"] for x in berjalan if x["sisa_jam"] is not None), default=None),
        "langkah": langkah,
        "kelengkapan": [{"kunci": k, "label": l, "ada": bool((inc.kelengkapan_klaim or {}).get(k))}
                        for k, l in KELENGKAPAN] if kb else [],
        "kondisi_akhir": inc.kondisi_akhir,
    }
