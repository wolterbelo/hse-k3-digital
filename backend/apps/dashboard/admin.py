from django.contrib import admin

from .models import ManHours


@admin.register(ManHours)
class ManHoursAdmin(admin.ModelAdmin):
    list_display = ("periode", "jumlah_pekerja", "total_jam", "catatan")
