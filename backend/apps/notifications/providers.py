"""
Penyedia (provider) pengiriman notifikasi.
Tambah provider baru cukup dengan membuat class turunan BaseProvider
lalu daftarkan di PROVIDERS di bawah.
"""
import os
import json
import logging

import requests
from django.conf import settings
from django.core.mail import send_mail

log = logging.getLogger("hse")


class SkipSend(Exception):
    """Dilempar bila penerima tidak punya alamat untuk kanal tsb (mis. no_hp kosong)."""


class BaseProvider:
    kanal = "BASE"

    def send(self, user, judul, pesan, prioritas="NORMAL", data=None):
        raise NotImplementedError


class ConsoleProvider(BaseProvider):
    """Mencetak notifikasi ke terminal. Dipakai saat development."""

    kanal = "CONSOLE"

    def send(self, user, judul, pesan, prioritas="NORMAL", data=None):
        icon = "🚨" if prioritas == "DARURAT" else "🔔"
        log.info("%s [%s] ke %s: %s - %s", icon, prioritas, user.username, judul, pesan)


class EmailProvider(BaseProvider):
    kanal = "EMAIL"

    def send(self, user, judul, pesan, prioritas="NORMAL", data=None):
        if not user.email:
            raise SkipSend("email kosong")
        subject = f"[{prioritas}] {judul}" if prioritas != "NORMAL" else judul
        send_mail(subject, pesan, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)


class WhatsAppProvider(BaseProvider):
    """
    WhatsApp via gateway HTTP. Default memakai format Fonnte:
        POST https://api.fonnte.com/send   header Authorization: <token>
        body: target=628xxx, message=...
    Untuk gateway lain (Wablas, Qontak, WhatsApp Cloud API) cukup ubah method ini.
    """

    kanal = "WHATSAPP"

    def send(self, user, judul, pesan, prioritas="NORMAL", data=None):
        if not user.no_hp:
            raise SkipSend("no_hp kosong")
        if not settings.WA_API_TOKEN:
            raise SkipSend("WA_API_TOKEN belum diisi")
        header = "🚨 *DARURAT* 🚨\n" if prioritas == "DARURAT" else ""
        resp = requests.post(
            settings.WA_API_URL,
            headers={"Authorization": settings.WA_API_TOKEN},
            data={"target": user.no_hp, "message": f"{header}*{judul}*\n\n{pesan}"},
            timeout=10,
        )
        resp.raise_for_status()


# Kanal notifikasi Android (harus sama dengan yang dibuat aplikasi di push_service.dart)
KANAL_SOS = "sos_alarm"  # harus sama dengan kanalSos di mobile/lib/services/push_service.dart
KANAL_UMUM = "umum"

_fcm_cache = {"creds": None, "project_id": None}


def _fcm_auth():
    """Ambil access token Google untuk FCM HTTP v1. Kredensial di-cache dan diperbarui otomatis."""
    from google.auth.transport.requests import Request  # import di sini agar opsional
    from google.oauth2 import service_account

    if _fcm_cache["creds"] is None:
        path = settings.FCM_CREDENTIALS_FILE
        _fcm_cache["creds"] = service_account.Credentials.from_service_account_file(
            path, scopes=["https://www.googleapis.com/auth/firebase.messaging"]
        )
        with open(path, encoding="utf-8") as f:
            _fcm_cache["project_id"] = json.load(f)["project_id"]
    creds = _fcm_cache["creds"]
    if not creds.valid:
        creds.refresh(Request())
    return creds.token, _fcm_cache["project_id"]


def fcm_message(token, judul, pesan, prioritas="NORMAL", data=None):
    """
    Isi pesan FCM.
    - SOS (DARURAT): pesan DATA saja. Aplikasi sendiri yang menampilkan alarm (kanal sos_alarm):
      suara alarm berulang sampai direspon, seperti alarm bahaya. Judul & isi dikirim di data.
    - Lainnya: notifikasi biasa yang ditampilkan sistem di kanal "umum".
    """
    darurat = prioritas == "DARURAT"
    payload = {k: str(v) for k, v in (data or {}).items()}
    payload["prioritas"] = prioritas
    if darurat:
        payload.update(judul=judul, pesan=pesan, kanal=KANAL_SOS)
        return {"message": {"token": token, "data": payload,
                            "android": {"priority": "HIGH", "ttl": "600s"}}}
    return {
        "message": {
            "token": token,
            "notification": {"title": judul, "body": pesan},
            "data": payload,
            "android": {
                "priority": "HIGH" if prioritas != "NORMAL" else "NORMAL",
                "ttl": "86400s",
                "notification": {
                    "channel_id": KANAL_UMUM,
                    "sound": "default",
                    "default_vibrate_timings": True,
                    "notification_priority": "PRIORITY_HIGH" if prioritas != "NORMAL" else "PRIORITY_DEFAULT",
                    "visibility": "PUBLIC",
                },
            },
        }
    }


class PushProvider(BaseProvider):
    """
    Push notification ke aplikasi mobile via Firebase Cloud Messaging (FCM HTTP v1).
    Butuh: google-auth (sudah di requirements.txt) dan file service account di FCM_CREDENTIALS_FILE.
    Token HP didaftarkan aplikasi lewat POST /api/auth/push-token/.
    """

    kanal = "PUSH"

    def send(self, user, judul, pesan, prioritas="NORMAL", data=None):
        if not user.fcm_token:
            raise SkipSend("HP belum terdaftar untuk push (fcm_token kosong)")
        if not settings.FCM_CREDENTIALS_FILE:
            raise SkipSend("FCM_CREDENTIALS_FILE belum diisi")
        if not os.path.exists(settings.FCM_CREDENTIALS_FILE):
            raise SkipSend(f"File kunci Firebase tidak ditemukan: {settings.FCM_CREDENTIALS_FILE}")
        access_token, project_id = _fcm_auth()
        body = fcm_message(user.fcm_token, judul, pesan, prioritas, data)
        resp = requests.post(
            f"https://fcm.googleapis.com/v1/projects/{project_id}/messages:send",
            headers={"Authorization": f"Bearer {access_token}"},
            json=body,
            timeout=10,
        )
        if resp.status_code in (400, 404) and "UNREGISTERED" in resp.text:
            # aplikasi sudah dihapus / token kadaluarsa: hapus agar tidak dicoba terus
            type(user).objects.filter(pk=user.pk).update(fcm_token="")
            raise SkipSend("token HP sudah tidak berlaku (aplikasi dihapus / login ulang)")
        resp.raise_for_status()


PROVIDERS = {p.kanal: p() for p in (ConsoleProvider, EmailProvider, WhatsAppProvider, PushProvider)}
