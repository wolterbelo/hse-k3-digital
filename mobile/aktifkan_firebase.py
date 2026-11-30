"""
Mengaktifkan push notification Firebase untuk aplikasi HP HSE K3.
Dijalankan lewat aktifkan-firebase.bat di folder proyek.

Yang dikerjakan (aman dijalankan berulang, file asli dicadangkan *.bak-firebase):
  1. Cek google-services.json ada di mobile/android/app dan package_name-nya cocok dengan namespace
  2. Tambah 1 baris plugin di mobile/android/settings.gradle.kts
  3. Tambah 1 baris plugin di mobile/android/app/build.gradle.kts
  4. Cek backend/firebase-key.json (kunci server) dan proyeknya sama dengan google-services.json
  5. Isi backend/.env: NOTIF_CHANNELS memuat PUSH, FCM_CREDENTIALS_FILE=firebase-key.json
"""
import glob
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANDROID = os.path.join(ROOT, "mobile", "android")
SETTINGS = os.path.join(ANDROID, "settings.gradle.kts")
APP = os.path.join(ANDROID, "app", "build.gradle.kts")
GS = os.path.join(ANDROID, "app", "google-services.json")
KEY = os.path.join(ROOT, "backend", "firebase-key.json")
ENV = os.path.join(ROOT, "backend", ".env")
PLUGIN = "com.google.gms.google-services"
VERSI = "4.4.4"

ok_semua = True


def info(teks):
    print("   " + teks)


def sukses(teks):
    print(" [OK] " + teks)


def gagal(teks):
    global ok_semua
    ok_semua = False
    print(" [!!] " + teks)


def baca(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def tulis(path, isi):
    cadangan = path + ".bak-firebase"
    if not os.path.exists(cadangan):
        shutil.copy2(path, cadangan)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(isi)


def baris_baru(isi):
    return "\r\n" if "\r\n" in isi else "\n"


def langkah_google_services():
    print("\n1) google-services.json")
    if not os.path.exists(GS):
        lain = glob.glob(os.path.join(ANDROID, "app", "google-services*.json"))
        if lain:
            gagal(f"Ditemukan '{os.path.basename(lain[0])}'. Ganti namanya menjadi persis: google-services.json")
        else:
            gagal("Belum ada. Unduh dari Firebase (Add app > Android) lalu taruh di:")
            info(os.path.join(ANDROID, "app"))
        return None
    try:
        data = json.load(open(GS, encoding="utf-8"))
    except ValueError:
        gagal("File google-services.json rusak / bukan JSON. Unduh ulang dari Firebase.")
        return None
    paket = [c.get("client_info", {}).get("android_client_info", {}).get("package_name")
             for c in data.get("client", [])]
    ns = None
    if os.path.exists(APP):
        m = re.search(r'namespace\s*=\s*"([^"]+)"', baca(APP))
        ns = m.group(1) if m else None
    if ns and ns not in paket:
        gagal(f"Package di Firebase {paket} tidak sama dengan namespace aplikasi '{ns}'.")
        info("Di Firebase: Project settings > Your apps > Add app > Android, isi package name: " + ns)
        info("lalu unduh google-services.json yang baru.")
        return None
    proyek = data.get("project_info", {}).get("project_id")
    sukses(f"ada, proyek Firebase '{proyek}', package '{ns or paket}'")
    return proyek


def langkah_settings():
    print("\n2) mobile\\android\\settings.gradle.kts")
    if not os.path.exists(SETTINGS):
        if os.path.exists(os.path.join(ANDROID, "settings.gradle")):
            gagal("Folder android memakai format lama (settings.gradle, bukan .kts). Tambahkan manual di blok plugins:")
            info(f'id "{PLUGIN}" version "{VERSI}" apply false')
        else:
            gagal("File tidak ditemukan. Sudahkah folder android dibuat dengan flutter create?")
        return
    isi = baca(SETTINGS)
    if PLUGIN in isi:
        sukses("baris plugin sudah ada, tidak diubah")
        return
    m = re.search(r"^plugins\s*\{[^\n]*\n", isi, re.M)
    if not m:
        gagal("Blok 'plugins {' tidak ditemukan. Kirim isi file ini untuk diperiksa.")
        return
    nl = baris_baru(isi)
    sisip = f'    id("{PLUGIN}") version "{VERSI}" apply false{nl}'
    tulis(SETTINGS, isi[:m.end()] + sisip + isi[m.end():])
    sukses(f'ditambahkan: id("{PLUGIN}") version "{VERSI}" apply false')


def langkah_app():
    print("\n3) mobile\\android\\app\\build.gradle.kts")
    if not os.path.exists(APP):
        gagal("File tidak ditemukan.")
        return
    isi = baca(APP)
    if "isCoreLibraryDesugaringEnabled" not in isi:
        gagal("Pengaturan desugaring belum ada. Ganti dulu isinya dengan mobile\\android-siap\\build.gradle.kts")
        return
    if PLUGIN in isi:
        sukses("baris plugin sudah ada, tidak diubah")
        return
    m = re.search(r'^([ \t]*)id\("com\.android\.application"\)[^\n]*\n', isi, re.M)
    if not m:
        gagal('Baris id("com.android.application") tidak ditemukan di blok plugins.')
        return
    nl = baris_baru(isi)
    sisip = f'{m.group(1)}id("{PLUGIN}"){nl}'
    tulis(APP, isi[:m.end()] + sisip + isi[m.end():])
    sukses(f'ditambahkan: id("{PLUGIN}")')


def langkah_kunci(proyek_app):
    print("\n4) backend\\firebase-key.json (kunci server)")
    if not os.path.exists(KEY):
        calon = []
        for p in glob.glob(os.path.join(ROOT, "backend", "*.json")):
            try:
                if json.load(open(p, encoding="utf-8")).get("type") == "service_account":
                    calon.append(p)
            except (ValueError, OSError):
                pass
        if calon:
            gagal(f"Ditemukan '{os.path.basename(calon[0])}'. Ganti namanya menjadi: firebase-key.json")
        else:
            gagal("Belum ada. Firebase > Project settings > Service accounts > Generate new private key,")
            info("simpan sebagai: " + KEY)
        return
    try:
        data = json.load(open(KEY, encoding="utf-8"))
    except ValueError:
        gagal("firebase-key.json rusak. Buat kunci baru di Firebase.")
        return
    if data.get("type") != "service_account":
        gagal("Ini bukan kunci server. Yang benar dari tab Service accounts > Generate new private key.")
        return
    if proyek_app and data.get("project_id") != proyek_app:
        gagal(f"Kunci untuk proyek '{data.get('project_id')}', tetapi aplikasi untuk proyek '{proyek_app}'.")
        info("Keduanya harus dari proyek Firebase yang sama.")
        return
    sukses(f"ada, proyek '{data.get('project_id')}'")


def langkah_env():
    print("\n5) backend\\.env")
    if not os.path.exists(ENV):
        gagal("backend\\.env belum ada. Jalankan siapkan.bat dulu.")
        return
    isi = baca(ENV)
    nl = baris_baru(isi)
    baru = isi
    m = re.search(r"^NOTIF_CHANNELS[ \t]*=[ \t]*([^\r\n]*)", baru, re.M)
    if m:
        kanal = [k.strip().upper() for k in m.group(1).strip().split(",") if k.strip()]
        if "PUSH" not in kanal:
            kanal.append("PUSH")
            baru = baru[:m.start()] + "NOTIF_CHANNELS=" + ",".join(kanal) + baru[m.end():].lstrip(" ")
    else:
        baru = baru.rstrip("\r\n") + nl + "NOTIF_CHANNELS=CONSOLE,PUSH" + nl
    m = re.search(r"^FCM_CREDENTIALS_FILE[ \t]*=[^\r\n]*", baru, re.M)
    if m:
        baru = baru[:m.start()] + "FCM_CREDENTIALS_FILE=firebase-key.json" + baru[m.end():]
    else:
        baru = baru.rstrip("\r\n") + nl + "FCM_CREDENTIALS_FILE=firebase-key.json" + nl
    if baru != isi:
        tulis(ENV, baru)
    kanal = re.search(r"^NOTIF_CHANNELS[ \t]*=[ \t]*([^\r\n]*)", baru, re.M).group(1).strip()
    sukses(f"NOTIF_CHANNELS={kanal}, FCM_CREDENTIALS_FILE=firebase-key.json")


def main():
    print("=" * 66)
    print(" AKTIFKAN FIREBASE (push notifikasi SOS)")
    print("=" * 66)
    if not os.path.isdir(ANDROID):
        gagal("Folder mobile\\android belum ada. Buat dulu dengan flutter create (lihat panduan fase 4).")
        return 1
    proyek = langkah_google_services()
    if proyek:  # baris plugin hanya boleh ditambahkan bila google-services.json sudah benar
        langkah_settings()
        langkah_app()
    else:
        info("\n   Baris Gradle TIDAK ditambahkan karena google-services.json belum benar.")
    langkah_kunci(proyek)
    langkah_env()
    print("\n" + "=" * 66)
    if ok_semua:
        print(" SELESAI. Langkah berikutnya:")
        print("  1. Panel Kontrol > kartu Backend > Restart")
        print("  2. CMD:  cd /d \"%s\"  lalu  flutter clean" % os.path.join(ROOT, "mobile"))
        print("  3. Klik buat-apk.bat, pasang APK baru di HP tim, login, izinkan notifikasi")
        print("  4. Di HP: menu titik tiga > Tes notifikasi SOS")
    else:
        print(" Ada yang belum beres (tanda [!!]). Perbaiki, lalu jalankan file ini lagi.")
    print(" Cadangan file asli: *.bak-firebase di folder yang sama.")
    print("=" * 66)
    return 0 if ok_semua else 1


if __name__ == "__main__":
    sys.exit(main())
