"""
Kosongkan semua data K3 untuk mulai dari nol, TANPA menghapus akun pengguna.

    python manage.py kosongkan_data          (menampilkan jumlah data lalu minta konfirmasi)
    python manage.py kosongkan_data --ya     (tanpa tanya, untuk skrip)

Yang DIHAPUS : semua laporan & catatan K3 (insiden, PTW, inspeksi, CAPA, SOS, HIRADC, JSA, pelatihan,
               toolbox, MCU, lingkungan kerja, limbah, APD, drill, P2K3, dokumen SMK3 + riwayat,
               jam kerja, sensor IoT, notifikasi, sertifikat pekerja) beserta file foto / scan-nya.
Yang DISIMPAN: akun pengguna (username, password, peran) dan profil perusahaan (nama, alamat, logo).
Dikembalikan : data master bawaan aplikasi (jenis limbah B3 & template checklist inspeksi),
               sama seperti saat aplikasi baru dipasang.

Sebelum menghapus, cadangan otomatis dibuat di folder backups/ (di luar folder backend):
- sebelum-kosong-<waktu>.json      : seluruh isi database (bisa dikembalikan dengan loaddata)
- sebelum-kosong-<waktu>.sqlite3   : salinan file database (bila memakai SQLite)
- sebelum-kosong-<waktu>-media.zip : seluruh foto / scan / file unggahan
Nomor dokumen otomatis mulai lagi dari 0001 karena dihitung dari data yang ada.
"""
import os
import shutil
import zipfile
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import ProtectedError, RestrictedError
from django.utils import timezone

# model yang TIDAK dihapus
DISIMPAN = {"accounts.User", "compliance.CompanyProfile"}
# data master: dihapus lalu diisi ulang dengan isi bawaan aplikasi (tidak dihitung sebagai "data lama")
MASTER = {"environment.WasteType", "inspections.ChecklistTemplate"}


def model_data():
    """Semua model milik aplikasi HSE (apps.*) kecuali yang disimpan."""
    hasil = []
    for cfg in apps.get_app_configs():
        if not cfg.name.startswith("apps."):
            continue
        for m in cfg.get_models():
            if m._meta.label not in DISIMPAN and not m._meta.proxy and m._meta.managed:
                hasil.append(m)
    return hasil


class Command(BaseCommand):
    help = "Hapus semua data K3 (kecuali akun pengguna & profil perusahaan) untuk mulai dari nol. Cadangan dibuat otomatis."

    def add_arguments(self, parser):
        parser.add_argument("--ya", action="store_true", help="Lewati konfirmasi.")
        parser.add_argument("--tanpa-cadangan", action="store_true", help="Jangan buat cadangan (tidak disarankan).")

    def handle(self, *args, **opt):
        models = model_data()
        jumlah = [(m, m.objects.count()) for m in models if m._meta.label not in MASTER]
        total = sum(n for _, n in jumlah)
        User = apps.get_model("accounts", "User")

        self.stdout.write("")
        self.stdout.write(self.style.WARNING("=== KOSONGKAN DATA K3 ==="))
        self.stdout.write(f"Database : {connection.settings_dict.get('NAME')}")
        self.stdout.write(f"Akun pengguna DISIMPAN : {User.objects.count()} akun")
        self.stdout.write("Profil perusahaan & logo DISIMPAN")
        self.stdout.write("")
        self.stdout.write("Data yang akan DIHAPUS:")
        for m, n in sorted(jumlah, key=lambda x: str(x[0]._meta.verbose_name_plural)):
            if n:
                self.stdout.write(f"  {n:>6}  {m._meta.verbose_name_plural}")
        self.stdout.write(f"  ------\n  {total:>6}  baris data")
        self.stdout.write("(Jenis limbah B3 & template checklist inspeksi dikembalikan ke isi bawaan aplikasi.)")

        if total == 0:
            self.stdout.write(self.style.SUCCESS("Database sudah kosong. Tidak ada yang dihapus."))
            return

        if not opt["ya"]:
            self.stdout.write("")
            jawab = input('Ketik KOSONGKAN (huruf besar) lalu Enter untuk melanjutkan, atau Enter saja untuk batal: ')
            if jawab.strip() != "KOSONGKAN":
                raise CommandError("Dibatalkan. Tidak ada data yang dihapus.")

        if not opt["tanpa_cadangan"]:
            self._cadangan()

        with transaction.atomic():
            sisa = list(models)
            for _ in range(len(sisa) + 1):  # ulangi bila ada urutan relasi yang menahan penghapusan
                gagal = []
                for m in sisa:
                    try:
                        m.objects.all().delete()
                    except (ProtectedError, RestrictedError):
                        gagal.append(m)
                if not gagal:
                    break
                sisa = gagal
            else:
                raise CommandError(f"Tidak bisa menghapus: {', '.join(m._meta.label for m in sisa)}")

            # data master bawaan aplikasi (seperti saat baru dipasang)
            from apps.compliance.master import isi_master
            isi_master(apps.get_model("environment", "WasteType"), apps.get_model("inspections", "ChecklistTemplate"),
                       apps.get_model("compliance", "CompanyProfile"))

        dihapus = self._hapus_file_media()
        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(f"SELESAI: {total} baris data dihapus, {dihapus} file unggahan dihapus."))
        self.stdout.write(f"Akun tersisa: {User.objects.count()}. Nomor dokumen mulai lagi dari 0001.")
        self.stdout.write("Jenis limbah B3 & template checklist inspeksi sudah dikembalikan ke isi bawaan.")
        self.stdout.write("Di HP: keluar (logout) lalu masuk lagi agar data lama di HP ikut bersih.")

    # ------------------------------------------------------------------
    def _folder_cadangan(self):
        folder = Path(settings.BASE_DIR).parent / "backups"
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def _cadangan(self):
        folder = self._folder_cadangan()
        cap = timezone.localtime().strftime("%Y%m%d-%H%M%S")
        dasar = folder / f"sebelum-kosong-{cap}"

        self.stdout.write("Membuat cadangan...")
        with open(f"{dasar}.json", "w", encoding="utf-8") as f:
            call_command("dumpdata", "--natural-foreign", "--exclude", "contenttypes", "--exclude", "auth.permission",
                         "--exclude", "admin.logentry", "--exclude", "sessions", "--indent", "1", stdout=f)
        self.stdout.write(f"  {dasar}.json")

        nama_db = connection.settings_dict.get("NAME")
        if connection.vendor == "sqlite" and nama_db and os.path.exists(str(nama_db)):
            connection.close()  # pastikan isi file database sudah lengkap sebelum disalin
            shutil.copy2(str(nama_db), f"{dasar}.sqlite3")
            self.stdout.write(f"  {dasar}.sqlite3")

        media = Path(settings.MEDIA_ROOT)
        if media.exists() and any(media.rglob("*")):
            with zipfile.ZipFile(f"{dasar}-media.zip", "w", zipfile.ZIP_DEFLATED) as z:
                for p in media.rglob("*"):
                    if p.is_file():
                        z.write(p, p.relative_to(media))
            self.stdout.write(f"  {dasar}-media.zip")

    def _hapus_file_media(self):
        """Hapus file unggahan yang tidak lagi dipakai. Logo perusahaan tidak disentuh."""
        media = Path(settings.MEDIA_ROOT)
        if not media.exists():
            return 0
        Profil = apps.get_model("compliance", "CompanyProfile")
        dipakai = {str((media / p.logo.name).resolve()) for p in Profil.objects.all() if p.logo}
        n = 0
        for p in sorted(media.rglob("*"), reverse=True):  # file dulu, lalu folder yang jadi kosong
            if p.is_file():
                if str(p.resolve()) in dipakai:
                    continue
                p.unlink()
                n += 1
            elif p.is_dir() and not any(p.iterdir()):
                p.rmdir()
        return n
