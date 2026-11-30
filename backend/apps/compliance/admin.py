from django.contrib import admin

from .models import CompanyProfile, ControlledDocument, DocumentRevision, P2K3Meeting


@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    list_display = ("nama", "nib", "no_sk_p2k3")


@admin.register(P2K3Meeting)
class P2K3MeetingAdmin(admin.ModelAdmin):
    list_display = ("nomor", "tanggal", "tempat", "pimpinan_rapat")
    readonly_fields = ("nomor",)


class DocumentRevisionInline(admin.TabularInline):
    model = DocumentRevision
    extra = 0
    can_delete = False
    fields = ("created_at", "jenis", "revisi", "tanggal_berlaku", "tanggal_tinjau", "file", "ringkasan", "oleh")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(ControlledDocument)
class ControlledDocumentAdmin(admin.ModelAdmin):
    inlines = (DocumentRevisionInline,)
    list_display = ("kode", "judul", "jenis", "elemen", "revisi", "tanggal_berlaku", "tanggal_tinjau", "dicabut")
    list_filter = ("jenis", "elemen", "dicabut")
    search_fields = ("kode", "judul")
