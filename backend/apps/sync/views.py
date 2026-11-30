"""
Offline-First Sync - sinkronisasi data saat aplikasi mobile kembali mendapat sinyal.

Prinsip:
1. Aplikasi membuat UUID sendiri untuk setiap data baru saat offline.
2. Saat online, aplikasi mengirim antrian ke  POST /api/sync/push/
   -> server membuat data yang belum ada. Kirim ulang data yang sama AMAN
      (idempoten): bila UUID sudah ada, server membalas status "exists".
   Koleksi: incidents, ptw, inspections, sos, jsa.
3. Aplikasi menarik perubahan dari server lewat GET /api/sync/pull/?since=<server_time terakhir>
   -> dapat status terbaru (mis. PTW sudah disetujui, laporan diverifikasi).
4. Foto diunggah terpisah setelah data induknya berhasil dibuat:
   POST /api/incidents/{id}/foto/
"""
from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.capa.models import CorrectiveAction
from apps.capa.serializers import CorrectiveActionSerializer
from apps.core.permissions import can_view_all, is_hse
from apps.emergency.models import SOSAlert
from apps.emergency.services import broadcast_sos
from apps.emergency.views import SOSAlertSerializer
from apps.incidents.models import Incident
from apps.incidents.serializers import IncidentSerializer
from apps.incidents.services import after_incident_created
from apps.inspections.models import ChecklistTemplate, Inspection
from apps.inspections.serializers import ChecklistTemplateSerializer, InspectionSerializer
from apps.inspections.services import after_inspection_created
from apps.ptw.models import PermitToWork
from apps.ptw.serializers import PermitToWorkSerializer
from apps.ptw.views import notify_new_ptw
from apps.risk.models import Jsa
from apps.risk.serializers import JsaSerializer
from apps.risk.views import notify_jsa_baru

# nama koleksi -> (model, serializer, field pemilik, hook setelah dibuat, hanya HSE?)
COLLECTIONS = {
    "incidents": (Incident, IncidentSerializer, "pelapor", after_incident_created, False),
    "ptw": (PermitToWork, PermitToWorkSerializer, "pemohon", notify_new_ptw, False),
    "inspections": (Inspection, InspectionSerializer, "inspektur", after_inspection_created, True),
    "sos": (SOSAlert, SOSAlertSerializer, "pelapor", broadcast_sos, False),
    "jsa": (Jsa, JsaSerializer, "dibuat_oleh", notify_jsa_baru, False),
}
MAX_ITEMS = 200


class SyncPushView(APIView):
    def post(self, request):
        result = {}
        for name, (Model, Ser, owner_field, hook, hse_only) in COLLECTIONS.items():
            items = request.data.get(name) or []
            if not isinstance(items, list):
                continue
            out = []
            for item in items[:MAX_ITEMS]:
                item_id = item.get("id")
                if not item_id:
                    out.append({"id": None, "status": "error", "errors": {"id": "UUID wajib dikirim"}})
                    continue
                existing = Model.objects.filter(pk=item_id).first()
                if existing:
                    out.append({"id": item_id, "status": "exists", "nomor": getattr(existing, "nomor", None)})
                    continue
                if hse_only and not is_hse(request.user):
                    out.append({"id": item_id, "status": "error", "errors": {"role": "Tidak berhak"}})
                    continue
                ser = Ser(data=item, context={"request": request})
                if not ser.is_valid():
                    out.append({"id": item_id, "status": "error", "errors": ser.errors})
                    continue
                with transaction.atomic():
                    extra = {owner_field: request.user}
                    if name == "ptw":
                        extra["status"] = "DIAJUKAN"
                    if name == "sos":
                        extra["sumber"] = "MANUAL"
                    obj = ser.save(**extra)
                    hook(obj)
                out.append({"id": str(obj.pk), "status": "created", "nomor": getattr(obj, "nomor", None)})
            result[name] = out
        result["server_time"] = timezone.now().isoformat()
        return Response(result)


class SyncPullView(APIView):
    def get(self, request):
        user = request.user
        since_raw = request.query_params.get("since")
        since = parse_datetime(since_raw) if since_raw else None
        if since is None:
            since = timezone.now() - timedelta(days=90)  # sinkron pertama: 90 hari terakhir
        ctx = {"request": request}
        view_all = can_view_all(user)

        inc = Incident.objects.filter(updated_at__gt=since).select_related("pelapor").prefetch_related("foto", "log")
        ptw = PermitToWork.objects.filter(updated_at__gt=since).prefetch_related("approvals__approver")
        capa = CorrectiveAction.objects.filter(updated_at__gt=since).select_related("pic", "incident", "inspection")
        if not view_all:
            inc = inc.filter(pelapor=user)
            ptw = ptw.filter(pemohon=user)
            capa = capa.filter(pic=user)
        insp = Inspection.objects.filter(updated_at__gt=since, inspektur=user) if is_hse(user) else Inspection.objects.none()
        # JSA: tim HSE & manajemen melihat semua; lainnya melihat JSA buatannya + JSA yang sudah disetujui
        jsa = Jsa.objects.filter(updated_at__gt=since).select_related("ptw", "dibuat_oleh", "disetujui_oleh")
        if not view_all:
            jsa = jsa.filter(Q(dibuat_oleh=user) | Q(status="DISETUJUI"))

        return Response({
            "server_time": timezone.now().isoformat(),
            "incidents": IncidentSerializer(inc[:500], many=True, context=ctx).data,
            "ptw": PermitToWorkSerializer(ptw[:500], many=True, context=ctx).data,
            "inspections": InspectionSerializer(insp[:200], many=True, context=ctx).data,
            "capa": CorrectiveActionSerializer(capa[:500], many=True, context=ctx).data,
            "jsa": JsaSerializer(jsa[:300], many=True, context=ctx).data,
            "checklist_templates": ChecklistTemplateSerializer(
                ChecklistTemplate.objects.filter(aktif=True), many=True).data,
        })
