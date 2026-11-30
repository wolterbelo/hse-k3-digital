from django.contrib import admin

from .models import SOSAlert


@admin.register(SOSAlert)
class SOSAlertAdmin(admin.ModelAdmin):
    list_display = ("created_at", "jenis", "sumber", "pelapor", "lokasi", "status", "ditangani_oleh")
    list_filter = ("status", "jenis", "sumber")


from .models import EmergencyDrill  # noqa: E402


@admin.register(EmergencyDrill)
class EmergencyDrillAdmin(admin.ModelAdmin):
    list_display = ("nomor", "jenis", "tanggal", "lokasi", "jumlah_peserta", "hasil")
    list_filter = ("jenis", "hasil")
    readonly_fields = ("nomor",)
