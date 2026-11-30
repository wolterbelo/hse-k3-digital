from django.contrib import admin

from .models import ToolboxAttendance, ToolboxMeeting, Training, TrainingParticipant


class PesertaInline(admin.TabularInline):
    model = TrainingParticipant
    extra = 0


@admin.register(Training)
class TrainingAdmin(admin.ModelAdmin):
    list_display = ("nomor", "judul", "jenis", "tanggal", "durasi_jam", "instruktur")
    list_filter = ("jenis",)
    search_fields = ("nomor", "judul")
    readonly_fields = ("nomor",)
    inlines = [PesertaInline]


class HadirInline(admin.TabularInline):
    model = ToolboxAttendance
    extra = 0


@admin.register(ToolboxMeeting)
class ToolboxAdmin(admin.ModelAdmin):
    list_display = ("nomor", "topik", "lokasi", "waktu", "pemimpin")
    search_fields = ("nomor", "topik", "lokasi")
    readonly_fields = ("nomor",)
    inlines = [HadirInline]
