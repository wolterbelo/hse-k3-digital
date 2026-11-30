from django.contrib import admin

from .models import Device, SensorReading


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("nama", "device_id", "lokasi", "aktif", "terakhir_kirim")
    readonly_fields = ("api_key",)


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ("waktu", "device", "parameter", "nilai", "satuan", "status")
    list_filter = ("parameter", "status", "device")
