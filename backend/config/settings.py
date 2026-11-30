"""
Pengaturan utama backend HSE K3 Digital.
Semua nilai yang sensitif / berbeda per server dibaca dari file .env
"""
import os
import sys
from datetime import timedelta
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_bool(key, default=False):
    return os.getenv(key, str(default)).strip().lower() in ("1", "true", "yes", "ya")


def env_list(key, default=""):
    return [x.strip() for x in os.getenv(key, default).split(",") if x.strip()]


SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-insecure-key-ganti-di-production")
DEBUG = env_bool("DEBUG", True)
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1,10.0.2.2")
if DEBUG:
    # Mode uji coba di laptop: izinkan semua alamat IP (WiFi/USB tethering sering berganti IP).
    # Di server online DEBUG=False, sehingga hanya domain di ALLOWED_HOSTS yang diterima.
    ALLOWED_HOSTS = ["*"]

# Domain HTTPS yang boleh mengirim form (login /admin) - wajib di server online
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS", "")

# Bila diakses lewat proxy HTTPS (Caddy / Nginx / Cloudflare Tunnel), percayai header protokolnya
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

if not DEBUG:
    USE_X_FORWARDED_HOST = True
    SESSION_COOKIE_SECURE = env_bool("SECURE_COOKIES", True)
    CSRF_COOKIE_SECURE = env_bool("SECURE_COOKIES", True)
    SECURE_CONTENT_TYPE_NOSNIFF = True

# ------------------------------------------------------------------
# Aplikasi
# ------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # pihak ketiga
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "django_filters",
    # modul HSE K3 (lihat folder apps/)
    "apps.core",
    "apps.accounts",
    "apps.notifications",
    "apps.incidents",
    "apps.ptw",
    "apps.inspections",
    "apps.capa",
    "apps.emergency",
    "apps.iot",
    "apps.dashboard",
    "apps.sync",
    # modul tambahan K3
    "apps.risk",
    "apps.training",
    "apps.health",
    "apps.environment",
    "apps.ppe",
    "apps.compliance",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ------------------------------------------------------------------
# Database: SQLite (default) atau PostgreSQL via DATABASE_URL
# ------------------------------------------------------------------
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if DATABASE_URL:
    DATABASES = {"default": dj_database_url.parse(DATABASE_URL, conn_max_age=600)}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_USER_MODEL = "accounts.User"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 6}},
]

if "test" in sys.argv:  # hash password cepat khusus saat menjalankan test
    PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

LANGUAGE_CODE = "id"
TIME_ZONE = os.getenv("TIME_ZONE", "Asia/Jakarta")
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# ------------------------------------------------------------------
# Penyimpanan file: lokal atau S3 / Alibaba OSS
# ------------------------------------------------------------------
if env_bool("USE_S3", False):
    STORAGES = {
        "default": {"BACKEND": "storages.backends.s3.S3Storage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_STORAGE_BUCKET_NAME = os.getenv("AWS_STORAGE_BUCKET_NAME")
    AWS_S3_REGION_NAME = os.getenv("AWS_S3_REGION_NAME")
    AWS_S3_ENDPOINT_URL = os.getenv("AWS_S3_ENDPOINT_URL") or None
    AWS_QUERYSTRING_AUTH = True  # URL foto bertanda tangan (tidak publik)

# ------------------------------------------------------------------
# REST API + JWT
# ------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.StandardPagination",
    "PAGE_SIZE": 50,
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=8),   # 1 shift kerja
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),  # pekerja lapangan jarang login ulang
    "AUTH_HEADER_TYPES": ("Bearer",),
}

CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
CORS_ALLOW_ALL_ORIGINS = DEBUG  # saat development semua origin boleh

# ------------------------------------------------------------------
# Notifikasi
# ------------------------------------------------------------------
NOTIF_CHANNELS = env_list("NOTIF_CHANNELS", "CONSOLE")
WA_API_URL = os.getenv("WA_API_URL", "https://api.fonnte.com/send")
WA_API_TOKEN = os.getenv("WA_API_TOKEN", "")
FCM_CREDENTIALS_FILE = os.getenv("FCM_CREDENTIALS_FILE", "")
if FCM_CREDENTIALS_FILE and not os.path.isabs(FCM_CREDENTIALS_FILE):
    FCM_CREDENTIALS_FILE = str(BASE_DIR / FCM_CREDENTIALS_FILE)  # relatif terhadap folder backend

# SOS yang belum ditangani dikirim ulang (python manage.py eskalasi_sos, dijadwalkan tiap menit)
SOS_ESKALASI_MENIT = int(os.getenv("SOS_ESKALASI_MENIT", "2"))
SOS_ESKALASI_MAKS = int(os.getenv("SOS_ESKALASI_MAKS", "5"))

EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "HSE K3 Digital <noreply@localhost>")
if not EMAIL_HOST_USER:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# ------------------------------------------------------------------
# Ambang batas sensor IoT (gas detector / lingkungan kerja)
# CONTOH SAJA - sesuaikan dengan NAB Permenaker No. 5 Tahun 2018
# dan setting alarm pada detektor yang dipakai di lapangan.
#   "parameter": {"warning": nilai, "alarm": nilai, "arah": "naik"/"turun"}
# ------------------------------------------------------------------
IOT_THRESHOLDS = {
    "H2S": {"satuan": "ppm", "warning": 5, "alarm": 10, "arah": "naik"},
    "CO": {"satuan": "ppm", "warning": 25, "alarm": 35, "arah": "naik"},
    "LEL": {"satuan": "%LEL", "warning": 10, "alarm": 20, "arah": "naik"},
    "O2": {"satuan": "%vol", "warning": 19.5, "alarm": 19.0, "arah": "turun"},
    "SUHU": {"satuan": "°C", "warning": 35, "alarm": 40, "arah": "naik"},
    "KEBISINGAN": {"satuan": "dBA", "warning": 85, "alarm": 100, "arah": "naik"},
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"hse": {"handlers": ["console"], "level": "INFO"}},
}
