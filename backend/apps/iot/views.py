from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import mixins, serializers, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import ADMIN, IsAdminRole, IsHSEOrReadOnly, role_of

from .models import Device, SensorReading
from .services import evaluate, handle_alarm


class DeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        fields = ("id", "device_id", "nama", "lokasi", "latitude", "longitude", "api_key", "aktif", "terakhir_kirim")
        read_only_fields = ("api_key", "terakhir_kirim")

    def to_representation(self, obj):
        data = super().to_representation(obj)
        req = self.context.get("request")
        if not (req and role_of(req.user) == ADMIN):
            data["api_key"] = "********"  # hanya admin yang boleh melihat API key
        return data


class SensorReadingSerializer(serializers.ModelSerializer):
    device_nama = serializers.CharField(source="device.nama", read_only=True)

    class Meta:
        model = SensorReading
        fields = ("id", "device", "device_nama", "parameter", "nilai", "satuan", "status", "waktu")


class DeviceViewSet(viewsets.ModelViewSet):
    serializer_class = DeviceSerializer
    queryset = Device.objects.all()

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsHSEOrReadOnly()]
        return [IsAdminRole()]


class SensorReadingViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = SensorReadingSerializer
    filterset_fields = ("device", "parameter", "status")
    queryset = SensorReading.objects.select_related("device")


class IoTIngestView(APIView):
    """
    Endpoint untuk perangkat sensor (ESP32 / gateway LoRa / PLC).
    Header : X-Device-Key: <api_key perangkat>
    Body   : {"device_id": "GAS-01", "readings": [{"parameter": "H2S", "nilai": 12.5}, ...]}
             "waktu" per bacaan opsional (ISO 8601), default = waktu server.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        key = request.headers.get("X-Device-Key", "")
        device = Device.objects.filter(device_id=request.data.get("device_id"), api_key=key, aktif=True).first()
        if not device:
            return Response({"detail": "Perangkat tidak dikenal atau API key salah."}, status=401)

        readings = request.data.get("readings") or []
        if not isinstance(readings, list) or not readings:
            return Response({"detail": "Field 'readings' wajib berupa list."}, status=400)

        now = timezone.now()
        hasil, alarm = [], None
        for r in readings:
            try:
                param = str(r["parameter"]).upper()
                nilai = float(r["nilai"])
            except (KeyError, TypeError, ValueError):
                return Response({"detail": f"Data tidak valid: {r}"}, status=400)
            status, satuan = evaluate(param, nilai)
            waktu = parse_datetime(r["waktu"]) if r.get("waktu") else now
            reading = SensorReading.objects.create(device=device, parameter=param, nilai=nilai,
                                                   satuan=r.get("satuan") or satuan, status=status, waktu=waktu)
            if status == "ALARM":
                alarm = handle_alarm(device, reading) or alarm
            hasil.append({"parameter": param, "nilai": nilai, "status": status})

        device.terakhir_kirim = now
        device.save(update_fields=["terakhir_kirim", "updated_at"])
        return Response({"diterima": len(hasil), "hasil": hasil, "sos_id": str(alarm.id) if alarm else None},
                        status=201)
