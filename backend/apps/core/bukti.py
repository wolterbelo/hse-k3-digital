"""
Bukti penutupan: file / scan yang WAJIB diunggah sebelum status dokumen boleh berubah ke status akhir.

Aturan di aplikasi (berlaku di web, aplikasi HP, dan API):
- PTW            -> SELESAI          : scan PTW (dan LOTO bila ada) yang sudah ditandatangani
- Insiden        -> SELESAI          : laporan investigasi / berita acara penutupan
- CAPA           -> SELESAI          : foto / dokumen bukti tindakan sudah dikerjakan
- HIRADC / JSA   -> DISETUJUI        : scan lembar yang sudah ditandatangani
- Dokumen SMK3   -> revisi naik, perpanjangan (tanggal berubah), diberlakukan kembali : file dokumen BARU
                 -> dicabut / tidak berlaku : bukti pencabutan (memo / berita acara)

Tanpa file, permintaan ditolak (HTTP 400) dan status TIDAK berubah.
"""
import os

from rest_framework.exceptions import ValidationError

BUKTI_MAKS_MB = 10
BUKTI_EKSTENSI = {".pdf", ".jpg", ".jpeg", ".png", ".webp", ".heic"}
BUKTI_ACCEPT = "application/pdf,image/*"


def cek_file_bukti(f, field="bukti", label="Bukti"):
    """Validasi satu file bukti (jenis & ukuran). Mengembalikan file bila valid."""
    ext = os.path.splitext(getattr(f, "name", "") or "")[1].lower()
    if ext not in BUKTI_EKSTENSI:
        raise ValidationError({field: f"{label} harus berupa PDF atau foto (JPG/PNG/WEBP/HEIC)."})
    if f.size > BUKTI_MAKS_MB * 1024 * 1024:
        raise ValidationError({field: f"Ukuran {label.lower()} maksimal {BUKTI_MAKS_MB} MB."})
    if f.size == 0:
        raise ValidationError({field: f"File {label.lower()} kosong."})
    return f


def wajib_bukti(request, field="bukti", label="Bukti", alasan=""):
    """
    Ambil file bukti dari permintaan multipart. Bila tidak ada -> tolak dengan pesan yang jelas,
    sehingga status tidak berubah.
    """
    f = request.FILES.get(field)
    if not f:
        pesan = f"Unggah {label.lower()} (scan / foto / PDF) terlebih dahulu."
        if alasan:
            pesan = f"{pesan} {alasan}"
        raise ValidationError({field: pesan, "detail": pesan})
    return cek_file_bukti(f, field, label)
