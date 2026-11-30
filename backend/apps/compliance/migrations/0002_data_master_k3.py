"""
Data master awal (aman dijalankan pada database yang sudah berisi data - tidak menimpa yang sudah ada):
- jenis limbah B3 yang umum di bengkel / pabrik manufaktur (kode Lampiran IX PP 22/2021)
- template checklist inspeksi berbasis peraturan (APAR, P3K, listrik, forklift, perancah)
- profil perusahaan kosong + contoh teks kebijakan K3
"""
from django.db import migrations

from apps.compliance.master import isi_master


def isi(apps, schema_editor):
    isi_master(apps.get_model("environment", "WasteType"), apps.get_model("inspections", "ChecklistTemplate"),
               apps.get_model("compliance", "CompanyProfile"))


class Migration(migrations.Migration):
    dependencies = [
        ("compliance", "0001_initial"),
        ("environment", "0001_initial"),
        ("inspections", "0001_initial"),
    ]

    operations = [migrations.RunPython(isi, migrations.RunPython.noop)]
