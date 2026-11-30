from django.contrib import admin

from .models import Incident, IncidentLog, IncidentPhoto


class PhotoInline(admin.TabularInline):
    model = IncidentPhoto
    extra = 0


class LogInline(admin.TabularInline):
    model = IncidentLog
    extra = 0
    readonly_fields = ("created_at", "oleh", "dari_status", "ke_status", "catatan")
    can_delete = False


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ("nomor", "judul", "kategori", "tingkat_keparahan", "status", "pelapor", "waktu_kejadian")
    list_filter = ("kategori", "status", "tingkat_keparahan")
    search_fields = ("nomor", "judul", "deskripsi", "lokasi")
    date_hierarchy = "waktu_kejadian"
    inlines = [PhotoInline, LogInline]
    readonly_fields = ("nomor",)
