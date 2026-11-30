from rest_framework import mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("id", "judul", "pesan", "prioritas", "dibaca", "terkait_tipe", "terkait_id", "created_at")


class NotificationViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """Lonceng notifikasi milik user yang sedang login (hanya kanal IN_APP)."""

    serializer_class = NotificationSerializer
    filterset_fields = ("dibaca", "prioritas")

    def get_queryset(self):
        return Notification.objects.filter(penerima=self.request.user, kanal="IN_APP")

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        return Response({"unread": self.get_queryset().filter(dibaca=False).count()})

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        n = self.get_queryset().filter(dibaca=False).update(dibaca=True)
        return Response({"updated": n})

    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        notif = self.get_object()
        notif.dibaca = True
        notif.save(update_fields=["dibaca", "updated_at"])
        return Response({"ok": True})
