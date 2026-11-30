from django.contrib import admin

from .models import WasteLog, WasteType


@admin.register(WasteType)
class WasteTypeAdmin(admin.ModelAdmin):
    list_display = ("kode", "nama", "kategori", "satuan", "masa_simpan_hari", "aktif")
    search_fields = ("kode", "nama")


@admin.register(WasteLog)
class WasteLogAdmin(admin.ModelAdmin):
    list_display = ("tanggal", "jenis", "arah", "jumlah", "tujuan", "no_manifest")
    list_filter = ("arah", "jenis")
    search_fields = ("no_manifest", "tujuan", "sumber")
