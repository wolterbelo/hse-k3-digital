from django.contrib import admin

from .models import CorrectiveAction


@admin.register(CorrectiveAction)
class CorrectiveActionAdmin(admin.ModelAdmin):
    list_display = ("nomor", "judul", "sumber_tipe", "pic", "tenggat", "status", "terlambat")
    list_filter = ("status", "sumber_tipe", "prioritas")
    search_fields = ("nomor", "judul", "tindakan")
    readonly_fields = ("nomor",)

    @admin.display(boolean=True)
    def terlambat(self, obj):
        return obj.terlambat
