"""
Panel Kontrol HSE K3 Digital
============================
Satu jendela untuk menjalankan dan memantau semua proses aplikasi di laptop:
  - Backend (Django, port 8000)   - Web (Vite, port 5173)
  - Eskalasi SOS (tiap 60 detik)  - Pengingat CAPA & K3 (harian 07:00)

Cara pakai: klik dua kali panel.bat di folder proyek.
Panel terbuka di http://127.0.0.1:8800 (hanya bisa diakses dari laptop ini).

Hanya memakai pustaka bawaan Python, tidak perlu instal apa pun.
Opsi:  --manual        jangan langsung menyalakan semua proses
       --tanpa-browser jangan membuka browser otomatis
       --port 8800     ganti port panel
"""
import argparse
import atexit
import collections
import datetime as dt
import json
import os
import re
import signal
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

WINDOWS = os.name == "nt"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND = os.path.join(ROOT, "backend")
WEB = os.path.join(ROOT, "web")
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

_seq = 0
_seq_lock = threading.Lock()


def next_seq():
    global _seq
    with _seq_lock:
        _seq += 1
        return _seq


def python_backend():
    for p in (os.path.join(BACKEND, ".venv", "Scripts", "python.exe"),
              os.path.join(BACKEND, ".venv", "bin", "python")):
        if os.path.exists(p):
            return p
    return sys.executable


def env_anak():
    env = dict(os.environ)
    env.update(PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8", NO_COLOR="1", FORCE_COLOR="0")
    return env


def port_terpakai(port):
    # Vite versi baru di Windows hanya mendengarkan "localhost" IPv6 (::1), Django di 0.0.0.0 (IPv4):
    # cek keduanya agar status "merespons" benar.
    for keluarga, alamat in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(keluarga, socket.SOCK_STREAM) as s:
                s.settimeout(0.3)
                if s.connect_ex((alamat, port)) == 0:
                    return True
        except OSError:
            continue  # IPv6 tidak aktif di komputer ini
    return False


def matikan_pohon(proc):
    """Hentikan proses beserta anak-anaknya (runserver & vite membuat proses anak)."""
    if proc.poll() is not None:
        return
    try:
        if WINDOWS:
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            try:
                proc.wait(5)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def popen(cmd, cwd):
    kw = dict(cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
              stdin=subprocess.DEVNULL, env=env_anak())
    if WINDOWS:
        kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    return subprocess.Popen(cmd, **kw)


class Log:
    def __init__(self, maks=3000):
        self.baris = collections.deque(maxlen=maks)
        self.lock = threading.Lock()

    def tulis(self, teks, jenis="out"):
        teks = ANSI.sub("", teks).rstrip("\r\n")
        if not teks.strip():
            return
        with self.lock:
            self.baris.append((next_seq(), time.strftime("%H:%M:%S"), jenis, teks))

    def sejak(self, seq):
        with self.lock:
            return [b for b in self.baris if b[0] > seq]

    def alirkan(self, proc):
        for raw in iter(proc.stdout.readline, b""):
            self.tulis(raw.decode("utf-8", errors="replace"))


class Layanan:
    """Proses yang terus berjalan (server)."""

    def __init__(self, kunci, nama, ket, cwd, perintah, port=None, persiapan=None, syarat=None):
        self.kunci, self.nama, self.ket, self.cwd = kunci, nama, ket, cwd
        self.perintah, self.port, self.syarat = perintah, port, syarat
        self.persiapan = persiapan or []
        self.log = Log()
        self.proc = None
        self.status = "berhenti"
        self.mulai = None
        self.kode_keluar = None
        self.sehat = None
        self._henti = False
        self.lock = threading.Lock()

    def jalankan(self):
        with self.lock:
            if self.status in ("berjalan", "menyiapkan"):
                return
            if self.syarat and not os.path.exists(self.syarat[0]):
                self.status = "gagal"
                self.log.tulis(self.syarat[1], "err")
                return
            if self.port and port_terpakai(self.port):
                self.status = "gagal"
                self.log.tulis(f"Port {self.port} sudah dipakai program lain. Tutup jendela "
                               f"jalankan.bat / {self.nama} yang lama, lalu klik Mulai lagi.", "err")
                return
            self._henti = False
            self.status = "menyiapkan" if self.persiapan else "berjalan"
            self.mulai = time.time()
            self.kode_keluar = None
        threading.Thread(target=self._jalan, daemon=True).start()

    def _jalan(self):
        for cmd in self.persiapan:
            if self._henti:
                break
            self.log.tulis("$ " + " ".join(cmd[-3:]), "sys")
            try:
                self.proc = popen(cmd, self.cwd)
            except OSError as e:
                self._gagal(f"Tidak bisa menjalankan perintah: {e}")
                return
            self.log.alirkan(self.proc)
            if self.proc.wait() != 0 and not self._henti:
                self._gagal("Langkah persiapan gagal. Baca pesan di atas.")
                return
        if self._henti:
            self._selesai(None)
            return
        self.status = "berjalan"
        self.log.tulis("$ " + " ".join(self.perintah[-4:]), "sys")
        try:
            self.proc = popen(self.perintah, self.cwd)
        except OSError as e:
            self._gagal(f"Tidak bisa menjalankan perintah: {e}")
            return
        self.log.alirkan(self.proc)
        self._selesai(self.proc.wait())

    def _gagal(self, pesan):
        self.log.tulis(pesan, "err")
        self.status = "gagal"

    def _selesai(self, kode):
        self.kode_keluar = kode
        if self._henti:
            self.status = "berhenti"
            self.log.tulis("Dihentikan dari panel.", "sys")
        elif kode not in (0, None):
            self._gagal(f"Proses berhenti sendiri (kode {kode}).")
        else:
            self.status = "berhenti"
            self.log.tulis("Proses selesai.", "sys")

    def hentikan(self):
        self._henti = True
        if self.proc:
            matikan_pohon(self.proc)
        if self.status == "menyiapkan":
            self.status = "berhenti"

    def mulai_ulang(self):
        self.hentikan()
        for _ in range(50):
            if self.status not in ("berjalan", "menyiapkan") and (not self.port or not port_terpakai(self.port)):
                break
            time.sleep(0.2)
        self.jalankan()

    def periksa(self):
        # cukup cek port terbuka, supaya log backend tidak penuh oleh permintaan panel
        self.sehat = port_terpakai(self.port) if self.status == "berjalan" and self.port else None

    def info(self):
        return dict(kunci=self.kunci, nama=self.nama, ket=self.ket, jenis="layanan", status=self.status,
                    pid=self.proc.pid if self.proc and self.status == "berjalan" else None,
                    durasi=int(time.time() - self.mulai) if self.mulai and self.status in ("berjalan", "menyiapkan") else None,
                    port=self.port, sehat=self.sehat, kode=self.kode_keluar)


class Tugas:
    """Perintah singkat yang dijalankan berkala (tiap N detik) atau harian (jam tertentu)."""

    def __init__(self, kunci, nama, ket, perintah_list, tiap_detik=None, jam=None, butuh=None, aktif=True):
        self.kunci, self.nama, self.ket = kunci, nama, ket
        self.perintah_list, self.tiap, self.jam, self.butuh = perintah_list, tiap_detik, jam, butuh
        self.aktif = aktif
        self.log = Log(1500)
        self.sedang = False
        self.terakhir = None
        self.hasil = None
        self.berkas_tgl = os.path.join(os.path.dirname(os.path.abspath(__file__)), f".{kunci}-terakhir")
        self.tgl_terakhir = None
        try:
            with open(self.berkas_tgl) as f:
                self.tgl_terakhir = dt.date.fromisoformat(f.read().strip())
        except (OSError, ValueError):
            pass
        self.lock = threading.Lock()
        threading.Thread(target=self._loop, daemon=True).start()

    def _siap(self):
        return self.butuh is None or self.butuh.status == "berjalan"

    def _loop(self):
        time.sleep(15)
        while True:
            try:
                if self.aktif and self._siap():
                    if self.tiap and (self.terakhir is None or time.time() - self.terakhir >= self.tiap):
                        self.jalankan(diam=True)
                    elif self.jam:
                        sekarang = dt.datetime.now()
                        if sekarang.strftime("%H:%M") >= self.jam and self.tgl_terakhir != sekarang.date():
                            self.jalankan()
            except Exception as e:  # jangan sampai loop mati
                self.log.tulis(f"Kesalahan panel: {e}", "err")
            time.sleep(5)

    def jalankan(self, diam=False):
        with self.lock:
            if self.sedang:
                return
            self.sedang = True
        try:
            if not self._siap():
                self.log.tulis(f"Dilewati: {self.butuh.nama} belum berjalan.", "sys")
                self.hasil = "menunggu"
                return
            self.tgl_terakhir = dt.date.today()
            if self.jam:
                try:
                    with open(self.berkas_tgl, "w") as f:
                        f.write(self.tgl_terakhir.isoformat())
                except OSError:
                    pass
            ok = True
            for cmd in self.perintah_list:
                p = popen(cmd, BACKEND)
                keluaran = [ANSI.sub("", r.decode("utf-8", errors="replace")) for r in iter(p.stdout.readline, b"")]
                kode = p.wait()
                isi = [k for k in keluaran if k.strip()]
                # mode diam: baris "0 SOS" tidak memenuhi log, hanya yang ada isinya
                if not diam or kode != 0 or any(not re.search(r":\s*0\b", k) for k in isi):
                    self.log.tulis("$ " + " ".join(cmd[-2:]), "sys")
                    for k in isi:
                        self.log.tulis(k, "err" if kode else "out")
                ok = ok and kode == 0
            self.hasil = "ok" if ok else "gagal"
        finally:
            self.terakhir = time.time()
            self.sedang = False

    def info(self):
        jadwal = f"tiap {self.tiap} detik" if self.tiap else f"harian {self.jam}"
        return dict(kunci=self.kunci, nama=self.nama, ket=self.ket, jenis="tugas", aktif=self.aktif,
                    status="berjalan" if self.sedang else ("aktif" if self.aktif else "nonaktif"),
                    jadwal=jadwal, hasil=self.hasil,
                    terakhir=time.strftime("%H:%M:%S", time.localtime(self.terakhir)) if self.terakhir else None)


def alamat_ip():
    ips = set()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            ips.add(s.getsockname()[0])
    except OSError:
        pass
    try:
        for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
            ips.add(ip)
    except OSError:
        pass
    return sorted(i for i in ips if not i.startswith("127.") and not i.startswith("169.254."))


# ---------------------------------------------------------------- susunan proses
PY = python_backend()
NPM = ["cmd", "/c", "npm", "run", "dev"] if WINDOWS else ["npm", "run", "dev"]

backend = Layanan("backend", "Backend", "Django API + admin · port 8000", BACKEND,
                  [PY, "manage.py", "runserver", "0.0.0.0:8000"], port=8000,
                  persiapan=[[PY, "manage.py", "migrate", "--noinput"]],
                  syarat=(os.path.join(BACKEND, "manage.py"), "Folder backend tidak ditemukan. Pastikan panel ada di folder proyek."))
web = Layanan("web", "Web", "Dashboard React (Vite) · port 5173", WEB, NPM, port=5173,
              syarat=(os.path.join(WEB, "node_modules"), "Pustaka web belum terpasang (folder web\\node_modules belum ada). Jalankan siapkan.bat dulu."))
eskalasi = Tugas("eskalasi", "Eskalasi SOS", "Siarkan ulang SOS yang belum ditangani",
                 [[PY, "manage.py", "eskalasi_sos"]], tiap_detik=60, butuh=backend)
pengingat = Tugas("pengingat", "Pengingat K3", "CAPA jatuh tempo, sertifikat, MCU, APAR, limbah B3",
                  [[PY, "manage.py", "kirim_pengingat_capa"], [PY, "manage.py", "kirim_pengingat_k3"]],
                  jam="07:00", butuh=backend)
lapor = Tugas("lapor", "Pengingat lapor kecelakaan", "Batas 2x24 jam lapor Disnaker / BPJS Ketenagakerjaan",
              [[PY, "manage.py", "pengingat_lapor_kecelakaan"]], tiap_detik=3600, butuh=backend)
LAYANAN = [backend, web]
SEMUA = {x.kunci: x for x in [backend, web, eskalasi, pengingat, lapor]}


def hentikan_semua():
    for s in LAYANAN:
        s.hentikan()


atexit.register(hentikan_semua)


def loop_kesehatan():
    while True:
        for s in LAYANAN:
            s.periksa()
        time.sleep(4)


# ---------------------------------------------------------------- server panel
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _host_ok(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def _json(self, data, kode=200):
        body = json.dumps(data).encode()
        self.send_response(kode)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._host_ok():
            return self._json({"error": "host ditolak"}, 403)
        u = urlparse(self.path)
        if u.path == "/":
            body = HALAMAN.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif u.path == "/api/status":
            self._json(dict(item=[x.info() for x in SEMUA.values()], ip=alamat_ip(),
                            waktu=time.strftime("%H:%M:%S"), folder=ROOT))
        elif u.path == "/api/log":
            q = parse_qs(u.query)
            x = SEMUA.get(q.get("k", [""])[0])
            if not x:
                return self._json({"error": "tidak dikenal"}, 404)
            self._json({"baris": x.log.sejak(int(q.get("after", ["0"])[0] or 0))})
        else:
            self._json({"error": "tidak ada"}, 404)

    def do_POST(self):
        # Header khusus mencegah situs lain memicu tombol panel dari browser (CSRF).
        if not self._host_ok() or self.headers.get("X-Panel") != "1":
            return self._json({"error": "ditolak"}, 403)
        n = int(self.headers.get("Content-Length") or 0)
        try:
            d = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return self._json({"error": "format salah"}, 400)
        aksi, k = d.get("aksi"), d.get("k")
        if k == "semua":
            if aksi == "mulai":
                backend.jalankan(); web.jalankan()
            elif aksi == "henti":
                hentikan_semua()
            return self._json({"ok": True})
        x = SEMUA.get(k)
        if not x:
            return self._json({"error": "tidak dikenal"}, 404)
        if isinstance(x, Layanan):
            fn = {"mulai": x.jalankan, "henti": x.hentikan, "ulang": x.mulai_ulang}.get(aksi)
        else:
            def ubah():
                x.aktif = not x.aktif
            fn = {"jalankan": x.jalankan, "aktif": ubah}.get(aksi)
        if not fn:
            return self._json({"error": "aksi tidak dikenal"}, 400)
        threading.Thread(target=fn, daemon=True).start()
        self._json({"ok": True})


HALAMAN = r"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Panel Kontrol HSE K3</title>
<style>
:root{--bg:#f3f6f3;--sf:#fff;--ink:#16231b;--mu:#5a6d60;--ln:#d3ddd5;--g:#0a7346;--gs:#e0f0e6;--y:#b07f00;--ys:#fff3c9;--r:#c42a1f;--rs:#fbe2de;--b:#1d5ca3;--bs:#e0eaf7;--code:#0f1a14;--codefg:#d7eadd;--codemu:#7f9e8a;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#0c1410;--sf:#131e18;--ink:#e4ede7;--mu:#9bb0a2;--ln:#26372d;--g:#3fc68b;--gs:#12301f;--y:#f3c33a;--ys:#352b0c;--r:#ff6a5c;--rs:#3a1612;--b:#6ea9ef;--bs:#132841;--code:#070d0a;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 "Segoe UI",system-ui,sans-serif}
.tape{height:8px;background:repeating-linear-gradient(-45deg,#e8aa00 0 12px,#16231b 12px 24px)}
header{background:var(--sf);border-bottom:1px solid var(--ln);padding:14px 20px;display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between}
h1{margin:0;font:800 22px/1.1 "Bahnschrift","Arial Narrow",sans-serif;text-transform:uppercase;letter-spacing:.02em}h1 span{color:var(--g)}
.sub{color:var(--mu);font-size:12.5px}
.links{display:flex;flex-wrap:wrap;gap:8px}
.links a,.chip{font:12px Consolas,monospace;padding:4px 10px;border-radius:99px;border:1px solid var(--ln);color:var(--ink);text-decoration:none;background:var(--bg)}
.links a:hover{border-color:var(--g);color:var(--g)}
.chip.hp{border-color:var(--b);color:var(--b)}
button{font:600 13px "Segoe UI",system-ui,sans-serif;padding:6px 12px;border-radius:7px;border:1px solid var(--ln);background:var(--sf);color:var(--ink);cursor:pointer}
button:hover{border-color:var(--ink)}button.pri{background:var(--g);border-color:var(--g);color:#fff}button.dgr{color:var(--r);border-color:var(--r)}
button:disabled{opacity:.4;cursor:default}
main{display:grid;grid-template-columns:minmax(300px,380px) 1fr;gap:16px;padding:16px 20px;height:calc(100vh - 110px);min-height:520px}
@media (max-width:860px){main{grid-template-columns:1fr;height:auto}#logbox{height:60vh}}
.list{display:grid;gap:10px;align-content:start;overflow:auto}
.item{background:var(--sf);border:1px solid var(--ln);border-left:6px solid var(--ln);border-radius:10px;padding:12px 14px;display:grid;gap:6px;cursor:pointer}
.item.sel{outline:2px solid var(--g);outline-offset:-1px}
.item.st-berjalan{border-left-color:var(--g)}.item.st-menyiapkan{border-left-color:var(--y)}.item.st-gagal{border-left-color:var(--r)}.item.st-aktif{border-left-color:var(--b)}
.row{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.nm{font-weight:700;font-size:15px}
.pill{font:600 11px Consolas,monospace;padding:2px 8px;border-radius:99px;text-transform:uppercase;letter-spacing:.04em;background:var(--bg);color:var(--mu)}
.pill.berjalan{background:var(--gs);color:var(--g)}.pill.menyiapkan{background:var(--ys);color:var(--y)}.pill.gagal{background:var(--rs);color:var(--r)}.pill.aktif{background:var(--bs);color:var(--b)}
.meta{font:12px Consolas,monospace;color:var(--mu);display:flex;gap:12px;flex-wrap:wrap}
.ok{color:var(--g)}.bad{color:var(--r)}
.btns{display:flex;gap:6px;flex-wrap:wrap}
.logwrap{display:grid;grid-template-rows:auto 1fr;gap:8px;min-width:0;min-height:0}
.logbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.logbar b{font-size:15px}
input[type=search]{font:13px "Segoe UI",sans-serif;padding:6px 10px;border-radius:7px;border:1px solid var(--ln);background:var(--sf);color:var(--ink);min-width:180px}
#logbox{background:var(--code);color:var(--codefg);border-radius:10px;padding:10px 12px;overflow:auto;font:12.5px/1.5 Consolas,"Cascadia Mono",monospace;white-space:pre-wrap;word-break:break-word;min-height:0}
#logbox .t{color:var(--codemu);margin-right:8px}
#logbox .sys{color:#7fb8ff}#logbox .err{color:#ff8a7e}#logbox .warn{color:#f3c33a}
label.cb{display:flex;gap:6px;align-items:center;font-size:13px;color:var(--mu)}
.empty{color:var(--codemu)}
</style></head><body>
<div class="tape"></div>
<header>
  <div><h1>Panel Kontrol <span>HSE K3</span></h1><div class="sub" id="folder"></div></div>
  <div class="links" id="links">
    <a href="http://localhost:5173" target="_blank">Dashboard web</a>
    <a href="http://localhost:8000/admin/" target="_blank">Admin</a>
  </div>
  <div class="btns"><button class="pri" onclick="aksi('semua','mulai')">Mulai semua</button><button class="dgr" onclick="aksi('semua','henti')">Hentikan semua</button></div>
</header>
<main>
  <div class="list" id="list"></div>
  <div class="logwrap">
    <div class="logbar"><b id="logttl">Log</b><input type="search" id="cari" placeholder="Cari di log…">
      <label class="cb"><input type="checkbox" id="ikut" checked> Ikuti baris terbaru</label>
      <label class="cb"><input type="checkbox" id="galat"> Hanya error</label>
      <button onclick="bersih()">Kosongkan tampilan</button></div>
    <div id="logbox"><span class="empty">Pilih salah satu proses di kiri untuk melihat lognya.</span></div>
  </div>
</main>
<script>
let pilih='backend',cache={},seq={},data=[];
const H={'Content-Type':'application/json','X-Panel':'1'};
function aksi(k,a){fetch('/api/aksi',{method:'POST',headers:H,body:JSON.stringify({k:k,aksi:a})}).then(()=>setTimeout(muat,400))}
function dur(s){if(s==null)return'';const h=Math.floor(s/3600),m=Math.floor(s%3600/60),d=s%60;return(h?h+'j ':'')+(m?m+'m ':'')+d+'d'}
function esc(t){return t.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}
function kartu(x){
  const sel=x.kunci===pilih?' sel':'';let meta='',btn='';
  if(x.jenis==='layanan'){
    const run=x.status==='berjalan'||x.status==='menyiapkan';
    meta=`<span>port ${x.port}</span>${x.pid?`<span>PID ${x.pid}</span>`:''}${x.durasi!=null?`<span>${dur(x.durasi)}</span>`:''}${x.sehat===true?'<span class="ok">● merespons</span>':x.sehat===false?'<span class="bad">● belum merespons</span>':''}`;
    btn=`<button ${run?'disabled':''} onclick="event.stopPropagation();aksi('${x.kunci}','mulai')">Mulai</button><button ${run?'':'disabled'} onclick="event.stopPropagation();aksi('${x.kunci}','henti')">Hentikan</button><button onclick="event.stopPropagation();aksi('${x.kunci}','ulang')">Restart</button>`;
  }else{
    meta=`<span>${x.jadwal}</span>${x.terakhir?`<span>terakhir ${x.terakhir}</span>`:''}${x.hasil==='ok'?'<span class="ok">● berhasil</span>':x.hasil==='gagal'?'<span class="bad">● gagal</span>':x.hasil==='menunggu'?'<span>● menunggu backend</span>':''}`;
    btn=`<button onclick="event.stopPropagation();aksi('${x.kunci}','jalankan')">Jalankan sekarang</button><button onclick="event.stopPropagation();aksi('${x.kunci}','aktif')">${x.aktif?'Matikan jadwal':'Nyalakan jadwal'}</button>`;
  }
  return `<div class="item st-${x.status}${sel}" onclick="ganti('${x.kunci}')"><div class="row"><span class="nm">${x.nama}</span><span class="pill ${x.status}">${x.status}</span></div><div class="sub">${x.ket}</div><div class="meta">${meta}</div><div class="btns">${btn}</div></div>`;
}
function muat(){fetch('/api/status').then(r=>r.json()).then(d=>{
  data=d.item;document.getElementById('list').innerHTML=d.item.map(kartu).join('');
  document.getElementById('folder').textContent=d.folder+' · '+d.waktu;
  const l=document.getElementById('links');l.querySelectorAll('.hp').forEach(e=>e.remove());
  d.ip.forEach(ip=>{const s=document.createElement('span');s.className='chip hp';s.title='Alamat server untuk aplikasi HP di WiFi yang sama';s.textContent='HP: http://'+ip+':8000';l.appendChild(s)});
}).catch(()=>{document.getElementById('folder').textContent='Panel tidak merespons. Apakah jendela panel.bat tertutup?'})}
function kelas(b){if(b[2]==='sys')return'sys';if(b[2]==='err'||/Traceback|Error|ERROR|Exception|" 5\d\d /.test(b[3]))return'err';if(/WARNING|Warning|" 4\d\d /.test(b[3]))return'warn';return''}
function render(){
  const box=document.getElementById('logbox'),q=document.getElementById('cari').value.toLowerCase(),g=document.getElementById('galat').checked;
  let rows=(cache[pilih]||[]).filter(b=>(!q||b[3].toLowerCase().includes(q))&&(!g||kelas(b)==='err'));
  box.innerHTML=rows.length?rows.slice(-1500).map(b=>`<div class="${kelas(b)}"><span class="t">${b[1]}</span>${esc(b[3])}</div>`).join(''):'<span class="empty">Belum ada log.</span>';
  if(document.getElementById('ikut').checked)box.scrollTop=box.scrollHeight;
}
function ambilLog(){fetch('/api/log?k='+pilih+'&after='+(seq[pilih]||0)).then(r=>r.json()).then(d=>{
  if(d.baris&&d.baris.length){cache[pilih]=(cache[pilih]||[]).concat(d.baris).slice(-3000);seq[pilih]=d.baris[d.baris.length-1][0];render()}
}).catch(()=>{})}
function ganti(k){pilih=k;const x=data.find(i=>i.kunci===k);document.getElementById('logttl').textContent='Log · '+(x?x.nama:k);muat();render();ambilLog()}
function bersih(){cache[pilih]=[];render()}
document.getElementById('cari').oninput=render;document.getElementById('galat').onchange=render;
ganti('backend');setInterval(muat,2000);setInterval(ambilLog,1000);
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser(description="Panel Kontrol HSE K3 Digital")
    ap.add_argument("--port", type=int, default=8800)
    ap.add_argument("--manual", action="store_true", help="jangan langsung menyalakan semua proses")
    ap.add_argument("--tanpa-browser", action="store_true")
    a = ap.parse_args()

    try:
        srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    except OSError:
        print(f"Port {a.port} sudah dipakai. Mungkin panel sudah terbuka di http://127.0.0.1:{a.port}")
        if not a.tanpa_browser:
            webbrowser.open(f"http://127.0.0.1:{a.port}")
        return 1
    def berhenti(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, berhenti)
    if hasattr(signal, "SIGBREAK"):  # Windows: jendela ditutup / Ctrl+Break
        signal.signal(signal.SIGBREAK, berhenti)

    threading.Thread(target=loop_kesehatan, daemon=True).start()
    if not a.manual:
        backend.jalankan()
        web.jalankan()
    url = f"http://127.0.0.1:{a.port}"
    print("=" * 64)
    print(f" PANEL KONTROL HSE K3 berjalan di {url}")
    print(" Jendela ini JANGAN ditutup selama aplikasi dipakai.")
    print(" Tekan Ctrl+C di jendela ini untuk mematikan semua proses.")
    print("=" * 64)
    if not a.tanpa_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nMenghentikan semua proses...")
    finally:
        hentikan_semua()
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
