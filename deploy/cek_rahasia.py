"""
Pemeriksa sebelum upload ke GitHub: menolak file rahasia / data pribadi / file terlalu besar.
Dipakai oleh upload-github.bat:  git diff --cached --name-only | python deploy/cek_rahasia.py
Keluar dengan kode 1 bila ada file yang tidak boleh diunggah.
"""
import fnmatch
import os
import sys

TERLARANG = [
    ("*/.env", "pengaturan berisi password/token"), (".env", "pengaturan berisi password/token"),
    ("*.env.prod", "pengaturan server"), ("*/.env.prod", "pengaturan server"),
    ("*firebase-key*.json", "kunci server Firebase"), ("*firebase-adminsdk*.json", "kunci server Firebase"),
    ("*google-services.json", "konfigurasi Firebase aplikasi"),
    ("*.key", "kunci SSH server"), ("*.pem", "kunci SSH/sertifikat"),
    ("*.keystore", "kunci tanda tangan APK"), ("*.jks", "kunci tanda tangan APK"),
    ("*key.properties", "password kunci APK"), ("*local.properties", "path laptop"),
    ("*.sqlite3", "database (data karyawan)"), ("*data-k3*.json", "ekspor database"),
    ("*server.cfg", "alamat & kunci server"), ("*.apk", "file APK"), ("*.tgz", "paket deploy"),
    ("backend/media/*", "foto laporan / logo"), ("secrets/*", "folder rahasia server"),
]
BOLEH = {"secrets/README.txt", "backend/.env.example", ".env.prod.example"}
BATAS_MB = 50


def main():
    masalah = []
    for baris in sys.stdin.read().splitlines():
        f = baris.strip().strip('"').replace("\\", "/")
        if not f or f in BOLEH:
            continue
        for pola, alasan in TERLARANG:
            if fnmatch.fnmatch(f, pola) or fnmatch.fnmatch(os.path.basename(f), pola):
                masalah.append(f"  {f}  ->  {alasan}")
                break
        else:
            if os.path.isfile(f) and os.path.getsize(f) > BATAS_MB * 1024 * 1024:
                masalah.append(f"  {f}  ->  lebih dari {BATAS_MB} MB")
    if masalah:
        print("\n*** DIBATALKAN: file berikut tidak boleh diunggah ke GitHub ***")
        print("\n".join(masalah))
        print("\nFile tetap aman di laptop. Bila file ini memang harus diabaikan, tambahkan ke .gitignore.")
        return 1
    print("   Pemeriksaan rahasia: aman.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
