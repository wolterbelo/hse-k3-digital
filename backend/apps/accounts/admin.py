from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Sertifikasi, User


class SertifikasiInline(admin.TabularInline):
    model = Sertifikasi
    extra = 0


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "nama", "role", "departemen", "no_hp", "is_active")
    list_filter = ("role", "departemen", "is_active")
    search_fields = ("username", "first_name", "last_name", "nik_karyawan")
    inlines = [SertifikasiInline]
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Data K3", {"fields": ("role", "nik_karyawan", "departemen", "jabatan", "no_hp", "fcm_token")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Data K3", {"fields": ("role", "first_name", "last_name", "departemen", "no_hp")}),
    )


@admin.register(Sertifikasi)
class SertifikasiAdmin(admin.ModelAdmin):
    list_display = ("nama", "user", "nomor", "berlaku_sampai", "status")
    search_fields = ("nama", "nomor", "user__username", "user__first_name")
