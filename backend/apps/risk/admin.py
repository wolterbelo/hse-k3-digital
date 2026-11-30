from django.contrib import admin

from .models import Hiradc, Jsa


@admin.register(Hiradc)
class HiradcAdmin(admin.ModelAdmin):
    list_display = ("nomor", "judul", "departemen", "tanggal", "revisi", "status")
    list_filter = ("status", "departemen")
    search_fields = ("nomor", "judul", "area")
    readonly_fields = ("nomor",)


@admin.register(Jsa)
class JsaAdmin(admin.ModelAdmin):
    list_display = ("nomor", "pekerjaan", "lokasi", "tanggal", "status")
    list_filter = ("status",)
    search_fields = ("nomor", "pekerjaan", "lokasi")
    readonly_fields = ("nomor",)
