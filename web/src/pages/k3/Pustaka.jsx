// Pustaka dokumen standar K3 + profil perusahaan (dipakai sebagai kop & data laporan)
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../api";
import { useAuth } from "../../auth";
import { ResourceForm } from "../../components/Resource";
import { DOKUMEN, GRUP, semesterIni } from "../../cetak/katalog";
import { POSISI_P2K3, UNSUR_P2K3 } from "../../labels";

const PROFIL_FIELDS = [
  { key: "nama", label: "Nama perusahaan", required: true },
  { key: "nib", label: "NIB" },
  { key: "alamat", label: "Alamat", type: "textarea", rows: 2 },
  { key: "kbli", label: "Bidang usaha / KBLI" },
  { key: "telepon", label: "Telepon" },
  { key: "email", label: "Email" },
  { key: "jumlah_tenaga_kerja_l", label: "Tenaga kerja laki-laki", type: "number", min: 0 },
  { key: "jumlah_tenaga_kerja_p", label: "Tenaga kerja perempuan", type: "number", min: 0 },
  { key: "no_bpjs_ketenagakerjaan", label: "No. pendaftaran BPJS Ketenagakerjaan" },
  { key: "pimpinan", label: "Nama pimpinan / direktur" },
  { key: "jabatan_pimpinan", label: "Jabatan pimpinan" },
  { key: "ahli_k3", label: "Ahli K3 / sekretaris P2K3" },
  { key: "no_sk_p2k3", label: "No. pengesahan P2K3" },
  { key: "tanggal_sk_p2k3", label: "Tanggal pengesahan P2K3", type: "date" },
  { key: "disnaker_tujuan", label: "Tujuan laporan P2K3", hint: "mis. Kepala Dinas Tenaga Kerja dan Transmigrasi Provinsi Jawa Barat", full: true },
  { type: "note", label: "Permenaker No. 13 Tahun 2025: P2K3 wajib dibentuk di tempat kerja dengan 100 pekerja atau lebih atau berisiko tinggi. Ketua dari unsur pimpinan, sekretaris Ahli K3, anggota dari unsur pengusaha dan pekerja dalam jumlah seimbang." },
  {
    key: "anggota_p2k3", label: "Susunan anggota P2K3", type: "rows", addLabel: "Tambah anggota",
    columns: [
      { key: "nama", label: "Nama", width: 180 },
      { key: "jabatan", label: "Jabatan di perusahaan", width: 200 },
      { key: "posisi", label: "Kedudukan", type: "select", options: POSISI_P2K3, width: 130 },
      { key: "unsur", label: "Unsur", type: "select", options: UNSUR_P2K3, width: 170 },
    ],
  },
  { key: "kebijakan_k3", label: "Teks kebijakan K3", type: "textarea", rows: 8 },
];

function linkKosong(d) {
  if (d.semester) return `/cetak/${d.id}/${semesterIni()}`;
  if (d.tunggal || d.periode || d.rekap) return null;
  return `/cetak/${d.id}/kosong`;
}
function linkData(d) {
  if (d.semester) return null;
  if (d.tunggal) return `/cetak/${d.id}/semua`;
  if (d.periode) return `/cetak/${d.id}/periode`;
  if (d.rekap) return `/cetak/${d.id}/rekap`;
  return null;
}

// Unggah / ganti / hapus logo perusahaan yang tampil di kop semua dokumen cetak
function LogoPerusahaan({ prof, onChange }) {
  const [sibuk, setSibuk] = useState(false);
  const [err, setErr] = useState("");
  const unggah = async (e) => {
    const f = e.target.files?.[0];
    e.target.value = "";
    if (!f) return;
    if (f.size > 2 * 1024 * 1024) { setErr("Ukuran logo maksimal 2 MB."); return; }
    const fd = new FormData();
    fd.append("logo", f);
    setSibuk(true); setErr("");
    try { onChange(await api("/profil-perusahaan/logo/", { method: "POST", body: fd })); }
    catch (x) { setErr(x.message || "Gagal mengunggah logo."); }
    finally { setSibuk(false); }
  };
  const hapus = async () => {
    setSibuk(true); setErr("");
    try { onChange(await api("/profil-perusahaan/logo/", { method: "DELETE" })); }
    catch (x) { setErr(x.message || "Gagal menghapus logo."); }
    finally { setSibuk(false); }
  };
  return (
    <section className="panel" style={{ marginBottom: 16 }}>
      <div className="panel-head"><h2>Logo perusahaan</h2></div>
      <div className="logo-box" style={{ padding: "4px 0" }}>
        <div className="logo-prev">
          {prof.logo_url ? <img src={prof.logo_url} alt="Logo perusahaan" /> : <span className="muted">Belum ada logo</span>}
        </div>
        <div>
          <p className="muted" style={{ margin: "0 0 8px" }}>Tampil di kop kiri atas semua dokumen cetak. PNG/JPG/WEBP, maks. 2 MB. Paling bagus PNG berlatar transparan.</p>
          <label className="btn" style={{ cursor: sibuk ? "wait" : "pointer" }}>
            {sibuk ? "Memproses..." : prof.logo_url ? "Ganti logo" : "Unggah logo"}
            <input id="logo-perusahaan" type="file" accept="image/png,image/jpeg,image/webp" hidden disabled={sibuk} onChange={unggah} />
          </label>
          {prof.logo_url && <button className="btn btn-ghost" style={{ marginLeft: 8 }} disabled={sibuk} onClick={hapus}>Hapus logo</button>}
          {err && <div className="alert alert-error" style={{ marginTop: 8 }}>{err}</div>}
        </div>
      </div>
    </section>
  );
}

export default function Pustaka() {
  const { isHSE } = useAuth();
  const [prof, setProf] = useState(null);
  const [edit, setEdit] = useState(false);
  const [saved, setSaved] = useState(false);
  useEffect(() => { api("/profil-perusahaan/").then(setProf); }, []);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Pustaka dokumen K3</h1>
          <p>Formulir dan laporan standar mengacu peraturan K3 Indonesia. Dokumen terisi otomatis dari data aplikasi, atau cetak kosong untuk diisi tangan. Gunakan "Simpan sebagai PDF" di dialog cetak untuk arsip digital.</p>
        </div>
        {isHSE && <button className="btn" onClick={() => setEdit(!edit)}>{edit ? "Tutup profil" : "Profil perusahaan & P2K3"}</button>}
      </div>

      {saved && <div className="alert alert-ok">Profil perusahaan tersimpan. Kop semua dokumen ikut diperbarui.</div>}
      {edit && prof && <LogoPerusahaan prof={prof} onChange={setProf} />}
      {edit && prof && (
        <ResourceForm url="/profil-perusahaan/" endpoint="/profil-perusahaan/" fields={PROFIL_FIELDS} data={prof}
          submitLabel="Simpan profil" onCancel={() => setEdit(false)}
          onDone={(p) => { setProf(p); setEdit(false); setSaved(true); }} />
      )}
      {prof && prof.nama === "PT. Nama Perusahaan" && !edit && (
        <div className="alert alert-warn">Isi profil perusahaan terlebih dahulu agar kop dokumen dan laporan P2K3 memakai data perusahaan Anda.</div>
      )}

      {GRUP.map((g) => (
        <section key={g} className="panel" style={{ marginBottom: 16 }}>
          <div className="panel-head"><h2>{g}</h2></div>
          <ul className="pustaka">
            {DOKUMEN.filter((d) => d.grup === g).map((d) => {
              const k = linkKosong(d), x = linkData(d);
              return (
                <li key={d.id}>
                  <div>
                    <div className="pustaka-kode">{d.kode}</div>
                    <b>{d.judul}</b>
                    <div className="small muted">{d.dasar}</div>
                    {d.ket && <div className="small">{d.ket}</div>}
                  </div>
                  <div className="pustaka-aksi">
                    {x && <Link className="btn btn-sm btn-primary" to={x} target="_blank">{d.periode ? "Cetak periode" : d.rekap ? "Cetak rekap" : "Cetak"}</Link>}
                    {d.semester && <Link className="btn btn-sm btn-primary" to={k} target="_blank">Buat laporan semester</Link>}
                    {k && !d.semester && <Link className="btn btn-sm" to={k} target="_blank">Formulir kosong</Link>}
                    {d.modul && !d.tunggal && <Link className="btn btn-sm btn-ghost" to={d.modul}>Isi dari data</Link>}
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      ))}
      <p className="muted small">Kode formulir (K3-FRM-xx) adalah penomoran contoh. Sesuaikan dengan sistem pengendalian dokumen perusahaan di <code>web/src/cetak/katalog.js</code>.</p>
    </>
  );
}
