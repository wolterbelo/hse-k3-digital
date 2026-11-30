from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("created_at", "kanal", "prioritas", "judul", "penerima", "status", "dibaca")
    list_filter = ("kanal", "prioritas", "status", "dibaca")
    search_fields = ("judul", "pesan", "penerima__username")
    readonly_fields = [f.name for f in Notification._meta.fields]
