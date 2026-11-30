from django.contrib import admin

from .models import ChecklistTemplate, Inspection, InspectionPhoto


@admin.register(ChecklistTemplate)
class ChecklistTemplateAdmin(admin.ModelAdmin):
    list_display = ("nama", "tipe", "aktif")
    list_filter = ("tipe", "aktif")


class PhotoInline(admin.TabularInline):
    model = InspectionPhoto
    extra = 0


@admin.register(Inspection)
class InspectionAdmin(admin.ModelAdmin):
    list_display = ("nomor", "tipe", "lokasi", "inspektur", "tanggal", "skor", "jumlah_temuan")
    list_filter = ("tipe",)
    search_fields = ("nomor", "lokasi")
    readonly_fields = ("nomor", "skor", "jumlah_temuan")
    inlines = [PhotoInline]
