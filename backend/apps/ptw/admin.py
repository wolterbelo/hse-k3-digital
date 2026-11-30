from django.contrib import admin

from .models import PermitToWork, PTWApproval


class ApprovalInline(admin.TabularInline):
    model = PTWApproval
    extra = 0


@admin.register(PermitToWork)
class PTWAdmin(admin.ModelAdmin):
    list_display = ("nomor", "judul", "jenis_pekerjaan", "lokasi", "status", "pemohon", "mulai", "selesai")
    list_filter = ("status", "jenis_pekerjaan")
    search_fields = ("nomor", "judul", "lokasi", "kontraktor")
    inlines = [ApprovalInline]
    readonly_fields = ("nomor",)
