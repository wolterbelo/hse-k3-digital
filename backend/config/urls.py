"""Peta URL utama. Semua endpoint API berada di bawah /api/"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.views import LoginView, MeView, PushTestView, PushTokenView, SertifikasiViewSet, UserViewSet
from apps.capa.views import CorrectiveActionViewSet
from apps.dashboard.views import DashboardSummaryView, ManHoursViewSet
from apps.emergency.views import SOSAlertViewSet
from apps.incidents.views import IncidentViewSet
from apps.inspections.views import ChecklistTemplateViewSet, InspectionViewSet
from apps.iot.views import DeviceViewSet, IoTIngestView, SensorReadingViewSet
from apps.notifications.views import NotificationViewSet
from apps.ptw.views import PermitToWorkViewSet
from apps.sync.views import SyncPullView, SyncPushView
from rest_framework_simplejwt.views import TokenRefreshView

from apps.compliance.views import (CompanyLogoView, CompanyProfileView, ControlledDocumentViewSet, KepatuhanView,
                                   P2K3MeetingViewSet)
from apps.emergency.views import EmergencyDrillViewSet
from apps.environment.views import WasteLogViewSet, WasteTypeViewSet
from apps.health.views import MedicalCheckupViewSet, WorkEnvMeasurementViewSet
from apps.ppe.views import ApdIssueViewSet
from apps.risk.views import HiradcViewSet, JsaViewSet
from apps.training.views import ToolboxMeetingViewSet, TrainingViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("sertifikasi", SertifikasiViewSet, basename="sertifikasi")
router.register("incidents", IncidentViewSet, basename="incident")
router.register("ptw", PermitToWorkViewSet, basename="ptw")
router.register("checklist-templates", ChecklistTemplateViewSet, basename="checklist-template")
router.register("inspections", InspectionViewSet, basename="inspection")
router.register("capa", CorrectiveActionViewSet, basename="capa")
router.register("sos", SOSAlertViewSet, basename="sos")
router.register("notifications", NotificationViewSet, basename="notification")
router.register("iot/devices", DeviceViewSet, basename="iot-device")
router.register("iot/readings", SensorReadingViewSet, basename="iot-reading")
router.register("man-hours", ManHoursViewSet, basename="man-hours")
# modul tambahan K3
router.register("hiradc", HiradcViewSet, basename="hiradc")
router.register("jsa", JsaViewSet, basename="jsa")
router.register("pelatihan", TrainingViewSet, basename="pelatihan")
router.register("toolbox", ToolboxMeetingViewSet, basename="toolbox")
router.register("mcu", MedicalCheckupViewSet, basename="mcu")
router.register("lingkungan-kerja", WorkEnvMeasurementViewSet, basename="lingkungan-kerja")
router.register("limbah/jenis", WasteTypeViewSet, basename="limbah-jenis")
router.register("limbah/log", WasteLogViewSet, basename="limbah-log")
router.register("apd", ApdIssueViewSet, basename="apd")
router.register("drill", EmergencyDrillViewSet, basename="drill")
router.register("p2k3", P2K3MeetingViewSet, basename="p2k3")
router.register("dokumen-smk3", ControlledDocumentViewSet, basename="dokumen-smk3")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/login/", LoginView.as_view(), name="login"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("api/auth/me/", MeView.as_view(), name="me"),
    path("api/auth/push-token/", PushTokenView.as_view(), name="push-token"),
    path("api/auth/push-token/tes/", PushTestView.as_view(), name="push-test"),
    path("api/dashboard/summary/", DashboardSummaryView.as_view(), name="dashboard-summary"),
    path("api/dashboard/kepatuhan/", KepatuhanView.as_view(), name="dashboard-kepatuhan"),
    path("api/profil-perusahaan/", CompanyProfileView.as_view(), name="profil-perusahaan"),
    path("api/profil-perusahaan/logo/", CompanyLogoView.as_view(), name="profil-logo"),
    path("api/sync/push/", SyncPushView.as_view(), name="sync-push"),
    path("api/sync/pull/", SyncPullView.as_view(), name="sync-pull"),
    path("api/iot/ingest/", IoTIngestView.as_view(), name="iot-ingest"),
    path("api/", include(router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "HSE K3 Digital - Admin"
admin.site.site_title = "HSE K3 Digital"
admin.site.index_title = "Back-office"
