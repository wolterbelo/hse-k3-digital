from django.contrib import admin

from .models import ApdIssue


@admin.register(ApdIssue)
class ApdIssueAdmin(admin.ModelAdmin):
    list_display = ("nomor", "penerima", "nama_item", "jumlah", "tanggal_serah", "diterima_pada")
    list_filter = ("kategori", "alasan")
    search_fields = ("nomor", "nama_item", "penerima__username", "penerima__first_name")
    readonly_fields = ("nomor",)
