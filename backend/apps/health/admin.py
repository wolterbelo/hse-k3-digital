from django.contrib import admin

from .models import MedicalCheckup, WorkEnvMeasurement


@admin.register(MedicalCheckup)
class MedicalCheckupAdmin(admin.ModelAdmin):
    list_display = ("pekerja", "jenis", "tanggal", "kelaikan", "berlaku_sampai")
    list_filter = ("jenis", "kelaikan")
    search_fields = ("pekerja__username", "pekerja__first_name", "pemeriksa")


@admin.register(WorkEnvMeasurement)
class WorkEnvMeasurementAdmin(admin.ModelAdmin):
    list_display = ("nomor", "tanggal", "lokasi", "parameter", "nilai", "satuan", "nab", "arah")
    list_filter = ("faktor",)
    search_fields = ("nomor", "lokasi", "parameter")
    readonly_fields = ("nomor",)
