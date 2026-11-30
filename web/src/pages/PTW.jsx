import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { BuktiDialog, LinkBukti } from "../components/Bukti";
import { Badge, ErrorBox, Field } from "../components/ui";
import { JENIS_PTW, STATUS_PTW, fmtDateTime } from "../labels";

const list = (s) => s.split(",").map((x) => x.trim()).filter(Boolean);

export default function PTW() {
  const { user } = useAuth();
  const [sp, setSp] = useSearchParams();
  const status = sp.get("status") || "";
  const [rows, setRows] = useState([]);
  const [sel, setSel] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [menutup, setMenutup] = useState(false);
  const [error, setError] = useState(null);

  const load = () => {
    const params = { ordering: "-mulai" };
    if (status) params[status.includes(",") ? "status__in" : "status"] = status;
    api("/ptw/", { params }).then((d) => setRows(d.results)).catch(setError);
  };
  useEffect(load, [status]);

  async function act(action, catatan = "") {
    setError(null);
    try {
      const p = await api(`/ptw/${sel.id}/${action}/`, { method: "POST", body: { catatan } });
      setSel(p);
      load();
    } catch (e) { setError(e); }
  }

  const role = user.role;
  const canApprove = sel && (
    (sel.status === "DIAJUKAN" && ["PENGAWAS", "ADMIN"].includes(role)) ||
    (sel.status === "DISETUJUI_PENGAWAS" && ["HSE_OFFICER", "ADMIN"].includes(role))
  );

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Izin kerja berbahaya (PTW)</h1>
          <p>Disetujui berjenjang: pengawas lalu HSE officer. Pekerjaan baru boleh dimulai saat status Aktif.</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
          {showForm ? "Tutup formulir" : "Ajukan izin kerja"}
        </button>
      </div>
      {showForm && <PTWForm onDone={() => { setShowForm(false); load(); }} />}
      <div className="filters">
        <select value={status} onChange={(e) => setSp(e.target.value ? { status: e.target.value } : {})} aria-label="Status">
          <option value="">Semua status</option>
          <option value="DIAJUKAN,DISETUJUI_PENGAWAS">Menunggu persetujuan</option>
          {Object.entries(STATUS_PTW).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
      </div>
      <ErrorBox error={error} />
      <div className="grid" style={{ gridTemplateColumns: sel ? "1.3fr 1fr" : "1fr", alignItems: "start" }}>
        <div className="panel table-wrap">
          <table className="tbl">
            <thead><tr><th>Nomor</th><th>Pekerjaan</th><th>Jadwal</th><th>Status</th></tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id} className="clickable" onClick={() => setSel(r)} style={sel?.id === r.id ? { background: "#f6f8f5" } : undefined}>
                  <td className="num">{r.nomor}</td>
                  <td><div style={{ fontWeight: 600 }}>{r.judul}</div><div className="muted small">{JENIS_PTW[r.jenis_pekerjaan]}, {r.lokasi}</div></td>
                  <td className="small">{fmtDateTime(r.mulai)}<br />s.d. {fmtDateTime(r.selesai)}</td>
                  <td><Badge value={r.status} label={STATUS_PTW[r.status]} /></td>
                </tr>
              ))}
            </tbody>
          </table>
          {rows.length === 0 && <div className="empty">Tidak ada izin kerja dengan status ini.</div>}
        </div>

        {sel && (
          <section className="panel panel-pad">
            <div style={{ display: "flex", justifyContent: "space-between", gap: 10 }}>
              <div><span className="num">{sel.nomor}</span><h2>{sel.judul}</h2></div>
              <div style={{ display: "flex", gap: 6, alignItems: "flex-start" }}>
                <Link className="btn btn-sm" to={`/cetak/ptw/${sel.id}`} target="_blank">Cetak izin</Link>
                <Link className="btn btn-sm" to={`/cetak/loto/${sel.id}`} target="_blank" title="Formulir Lock Out - Tag Out untuk pekerjaan ini">Cetak LOTO</Link>
                <button className="btn btn-ghost btn-sm" onClick={() => setSel(null)} aria-label="Tutup detail">Tutup</button>
              </div>
            </div>
            <p className="muted">{JENIS_PTW[sel.jenis_pekerjaan]}, {sel.lokasi}, {sel.jumlah_pekerja} pekerja{sel.kontraktor && `, ${sel.kontraktor}`}</p>
            {sel.deskripsi && <p>{sel.deskripsi}</p>}
            <Tags k="Bahaya" v={sel.bahaya} />
            <Tags k="Pengendalian" v={sel.pengendalian} />
            <Tags k="APD wajib" v={sel.apd} />
            <h3 style={{ margin: "14px 0 8px" }}>Persetujuan</h3>
            <ul className="timeline">
              <li><b>Diajukan</b><div className="small muted">{sel.pemohon_nama}, {fmtDateTime(sel.created_at)}</div></li>
              {sel.approvals.map((a) => (
                <li key={a.id}>
                  <b>{a.keputusan === "DISETUJUI" ? "Disetujui" : "Ditolak"} {a.tahap === "HSE" ? "HSE officer" : "pengawas"}</b>
                  <div className="small muted">{a.approver_nama}, {fmtDateTime(a.created_at)}</div>
                  {a.catatan && <div className="small">{a.catatan}</div>}
                </li>
              ))}
            </ul>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginTop: 8 }}>
              {canApprove && <>
                <button className="btn btn-ok" onClick={() => act("setujui", prompt("Catatan persetujuan (opsional)") || "")}>Setujui</button>
                <button className="btn btn-danger" onClick={() => { const c = prompt("Alasan penolakan"); if (c !== null) act("tolak", c); }}>Tolak</button>
              </>}
              {sel.status === "AKTIF" && (
                <button className="btn" onClick={() => setMenutup(true)}>Tutup izin, pekerjaan selesai</button>
              )}
              <Badge value={sel.status} label={STATUS_PTW[sel.status]} />
            </div>
            {sel.status === "SELESAI" && (
              <div className="bukti-ringkas">
                <b>Penutupan</b> {fmtDateTime(sel.ditutup_pada)}{sel.catatan_penutupan && ` - ${sel.catatan_penutupan}`}
                <div><LinkBukti url={sel.bukti_penutupan} label="Lihat scan PTW bertanda tangan" kosong="Ditutup sebelum aturan bukti berlaku (tanpa scan)" /></div>
              </div>
            )}
            {menutup && (
              <BuktiDialog
                judul={`Tutup ${sel.nomor}`}
                penjelasan="Unggah scan / foto lembar PTW (dan LOTO bila ada) yang sudah ditandatangani penutupannya: area aman, peralatan kembali normal."
                labelFile="Scan PTW bertanda tangan"
                catatan={{ label: "Catatan penutupan", placeholder: "Area sudah aman, gembok LOTO sudah dilepas..." }}
                tombol="Unggah & tutup izin"
                onBatal={() => setMenutup(false)}
                onKirim={async (fd) => {
                  const p = await api(`/ptw/${sel.id}/tutup/`, { method: "POST", body: fd });
                  setMenutup(false); setSel(p); load();
                }}
              />
            )}
          </section>
        )}
      </div>
    </>
  );
}

function Tags({ k, v }) {
  if (!v?.length) return null;
  return (
    <div style={{ marginBottom: 8 }}>
      <span className="muted small">{k}: </span>
      {v.map((x) => <span key={x} className="badge badge-mute" style={{ marginRight: 4 }}>{x}</span>)}
    </div>
  );
}

function PTWForm({ onDone }) {
  const now = new Date();
  now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
  const later = new Date(now.getTime() + 8 * 3600e3);
  const [f, setF] = useState({
    jenis_pekerjaan: "PANAS", judul: "", lokasi: "", deskripsi: "", kontraktor: "", jumlah_pekerja: 2,
    mulai: now.toISOString().slice(0, 16), selesai: later.toISOString().slice(0, 16),
    bahaya: "", pengendalian: "", apd: "Helm, Sepatu safety",
  });
  const [error, setError] = useState(null);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    try {
      await api("/ptw/", { method: "POST", body: {
        ...f, jumlah_pekerja: +f.jumlah_pekerja,
        mulai: new Date(f.mulai).toISOString(), selesai: new Date(f.selesai).toISOString(),
        bahaya: list(f.bahaya), pengendalian: list(f.pengendalian), apd: list(f.apd),
      } });
      onDone();
    } catch (err) { setError(err); }
  }

  return (
    <form className="panel panel-pad" style={{ marginBottom: 16 }} onSubmit={submit}>
      <ErrorBox error={error} />
      <div className="form-grid">
        <Field label="Jenis pekerjaan">
          <select value={f.jenis_pekerjaan} onChange={set("jenis_pekerjaan")}>
            {Object.entries(JENIS_PTW).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </Field>
        <Field label="Judul pekerjaan"><input value={f.judul} onChange={set("judul")} required /></Field>
        <Field label="Lokasi"><input value={f.lokasi} onChange={set("lokasi")} required /></Field>
        <Field label="Kontraktor (bila ada)"><input value={f.kontraktor} onChange={set("kontraktor")} /></Field>
        <Field label="Mulai"><input type="datetime-local" value={f.mulai} onChange={set("mulai")} required /></Field>
        <Field label="Selesai"><input type="datetime-local" value={f.selesai} onChange={set("selesai")} required /></Field>
        <Field label="Jumlah pekerja"><input type="number" min="1" value={f.jumlah_pekerja} onChange={set("jumlah_pekerja")} /></Field>
        <Field label="APD wajib" hint="Pisahkan dengan koma"><input value={f.apd} onChange={set("apd")} /></Field>
        <Field label="Potensi bahaya" hint="Pisahkan dengan koma"><input value={f.bahaya} onChange={set("bahaya")} placeholder="Percikan api, bahan mudah terbakar" /></Field>
        <Field label="Pengendalian" hint="Pisahkan dengan koma"><input value={f.pengendalian} onChange={set("pengendalian")} placeholder="Fire watch, APAR siaga" /></Field>
      </div>
      <Field label="Uraian pekerjaan"><textarea value={f.deskripsi} onChange={set("deskripsi")} /></Field>
      <button className="btn btn-primary">Ajukan izin kerja</button>
    </form>
  );
}
