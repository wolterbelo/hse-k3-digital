"""
ViewSet dasar untuk modul-modul K3 yang dikelola tim HSE.

- Semua user login boleh MEMBACA (kecuali modul yang membatasi lewat get_queryset).
- Hanya Pengawas / HSE Officer / Admin yang boleh MENAMBAH, MENGUBAH, MENGHAPUS.
- Field `dibuat_oleh` diisi otomatis dengan user yang sedang login (bila model punya field itu).
"""
from rest_framework import viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from .permissions import IsHSEOrReadOnly


class HSEManagedViewSet(viewsets.ModelViewSet):
    permission_classes = [IsHSEOrReadOnly]
    parser_classes = (JSONParser, MultiPartParser, FormParser)

    def _has_field(self, name):
        model = self.get_serializer_class().Meta.model
        return any(f.name == name for f in model._meta.get_fields())

    def perform_create(self, serializer):
        if self._has_field("dibuat_oleh"):
            serializer.save(dibuat_oleh=self.request.user)
        else:
            serializer.save()


class ReplaceNestedMixin:
    """
    Untuk serializer yang punya daftar anak (mis. peserta pelatihan).
    Setiap kali disimpan, daftar anak lama dihapus lalu diganti dengan isi baru,
    sehingga form cukup mengirim daftar lengkap.
    Atur: nested_field = "peserta", nested_model = Model, nested_fk = "training"
    """

    nested_field = None
    nested_model = None
    nested_fk = None

    def _save_children(self, instance, rows):
        if rows is None:
            return
        self.nested_model.objects.filter(**{self.nested_fk: instance}).delete()
        for row in rows:
            row = {k: v for k, v in row.items() if k != "id"}
            self.nested_model.objects.create(**{self.nested_fk: instance}, **row)

    def create(self, validated_data):
        rows = validated_data.pop(self.nested_field, None)
        instance = super().create(validated_data)
        self._save_children(instance, rows)
        return instance

    def update(self, instance, validated_data):
        rows = validated_data.pop(self.nested_field, None)
        instance = super().update(instance, validated_data)
        self._save_children(instance, rows)
        return instance
