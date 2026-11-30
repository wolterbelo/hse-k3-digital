"""
Hak akses berbasis peran (role).

PEKERJA      : pekerja lapangan - lapor bahaya, ajukan PTW, tombol SOS
PENGAWAS     : supervisor lapangan - setujui PTW tahap 1, inspeksi
HSE_OFFICER  : petugas K3 - verifikasi laporan, setujui PTW tahap 2, CAPA
MANAJEMEN    : manajemen & auditor - lihat semua data + dashboard (read-only)
ADMIN        : administrator sistem - semua akses
"""
from rest_framework.permissions import SAFE_METHODS, BasePermission

PEKERJA = "PEKERJA"
PENGAWAS = "PENGAWAS"
HSE_OFFICER = "HSE_OFFICER"
MANAJEMEN = "MANAJEMEN"
ADMIN = "ADMIN"

ROLE_CHOICES = [
    (PEKERJA, "Pekerja Lapangan"),
    (PENGAWAS, "Pengawas / Supervisor"),
    (HSE_OFFICER, "HSE Officer"),
    (MANAJEMEN, "Manajemen & Audit"),
    (ADMIN, "Administrator"),
]

# Peran yang boleh MENGELOLA data K3 (verifikasi, approve, inspeksi, CAPA)
HSE_ROLES = {PENGAWAS, HSE_OFFICER, ADMIN}
# Peran yang boleh MELIHAT semua data perusahaan
VIEW_ALL_ROLES = HSE_ROLES | {MANAJEMEN}


def role_of(user):
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser:
        return ADMIN
    return getattr(user, "role", None)


def can_view_all(user):
    return role_of(user) in VIEW_ALL_ROLES


def is_hse(user):
    return role_of(user) in HSE_ROLES


class IsHSE(BasePermission):
    message = "Hanya Pengawas / HSE Officer / Admin yang boleh melakukan aksi ini."

    def has_permission(self, request, view):
        return is_hse(request.user)


class IsHSEOrReadOnly(BasePermission):
    """Semua user login boleh membaca; hanya tim HSE yang boleh menulis."""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return is_hse(request.user)


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return role_of(request.user) == ADMIN
