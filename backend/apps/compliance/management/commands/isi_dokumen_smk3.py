"""
Isi daftar induk dokumen SMK3 dengan dokumen standar (per 12 elemen PP 50/2012).

    python manage.py isi_dokumen_smk3            semua elemen
    python manage.py isi_dokumen_smk3 --elemen 6 hanya elemen 6

Tidak menimpa dokumen yang kodenya sudah ada. Dokumen baru berstatus "Belum ada file".
"""
from django.core.management.base import BaseCommand

from apps.compliance.dokumen_standar import isi_dokumen_standar


class Command(BaseCommand):
    help = "Tambahkan daftar dokumen standar SMK3 ke daftar induk (yang belum ada saja)."

    def add_arguments(self, parser):
        parser.add_argument("--elemen", type=int, choices=range(1, 13), help="Hanya elemen tertentu (1-12).")

    def handle(self, *args, **opt):
        dibuat, dilewati = isi_dokumen_standar(opt.get("elemen"))
        self.stdout.write(self.style.SUCCESS(f"{dibuat} dokumen ditambahkan, {dilewati} sudah ada (dilewati)."))
        self.stdout.write("Status dokumen baru: 'Belum ada file'. Unggah file yang sudah disahkan beserta tanggal berlakunya.")
