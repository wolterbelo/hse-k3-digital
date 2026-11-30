import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { BuktiDialog, LinkBukti } from "../components/Bukti";
import { Badge, ErrorBox, Field } from "../components/ui";
import { STATUS_CAPA, fmtDate } from "../labels";

export default function Capa() {
  const { isHSE, user } = useAuth();
  const [sp, setSp] = useSearchParams();
  const [rows, setRows] = useState([]);
  const [error, setError] = useState(null);
  const [lapor, setLapor] = useState(null); // CAPA yang sedang dilaporkan selesai
  const status = sp.get("status") || "";
  const terlambat = sp.get("terlambat") || "";
  const showForm = sp.get("baru") === "1";

  const load = () =>
    api("/capa/", { params: { status, terlambat, ordering: "tenggat" } }).then((d) => setRows(d.results)).catch(setError);
  useEffect(() => { load(); }, [status, terlambat]);

  async function act(c, action, body = {}) {
    setError(null);
    try { await api(`/capa/${c.id}/${action}/`, { method: "POST", body }); load(); } catch (e) { setError(e); }
  }

  const setFilter = (k, v) => { const n = new URLSearchParams(sp); v ? n.set(k, v) : n.delete(k); setSp(n); };

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Tindakan perbaikan (CAPA)</h1>
          <p>PIC mengerjakan lalu melapor selesai, HSE memverifikasi sebelum ditutup.</p>
        </div>
        {isHSE && <button className="btn btn-primary" onClick={() => setFilter("baru", showForm ? "" : "1")}>
          {showForm ? "Tutup formulir" : "Buat CAPA"}
        </button>}
      </div>
      {showForm && <CapaForm incident={sp.get("incident")} onDone={() => { setFilter("baru", ""); load(); }} />}
      <div className="filters">
        <select value={status} onChange={(e) => setFilter("status", e.target.value)} aria-label="Status">
          <option value="">Semua status</option>
          {Object.entries(STATUS_CAPA).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
        <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <input type="checkbox" style={{ width: "auto" }} checked={!!terlambat} onChange={(e) => setFilter("terlambat", e.target.checked ? "1" : "")} />
          Hanya yang lewat tenggat
        </label>
      </div>
      <ErrorBox error={error} />
      <div className="panel table-wrap">
        <table className="tbl">
          <thead><tr><th>Nomor</th><th>Tindakan</th><th>Sumber</th><th>PIC</th><th>Tenggat</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {rows.map((c) => {
              const isPic = c.pic === user.id;
              return (
                <tr key={c.id}>
                  <td className="num">{c.nomor}</td>
                  <td><div style={{ fontWeight: 600 }}>{c.judul}</div><div className="muted small">{c.tindakan}</div></td>
                  <td className="small">{c.sumber_nomor || "Audit / lainnya"}</td>
                  <td>{c.pic_nama}</td>
                  <td style={{ color: c.terlambat ? "var(--merah)" : undefined, fontWeight: c.terlambat ? 600 : 400 }}>
                    {fmtDate(c.tenggat)}{c.terlambat && <div className="small">Terlambat</div>}
                  </td>
                  <td>
                    <Badge value={c.status} label={STATUS_CAPA[c.status]} />
                    {["SELESAI", "TERVERIFIKASI"].includes(c.status) && <div className="small"><LinkBukti url={c.bukti} /></div>}
                  </td>
                  <td style={{ whiteSpace: "nowrap" }}>
                    {c.status === "TERBUKA" && (isPic || isHSE) && <button className="btn btn-sm" onClick={() => act(c, "mulai")}>Mulai</button>}
                    {["TERBUKA", "PROSES"].includes(c.status) && (isPic || isHSE) && (
                      <button className="btn btn-sm" onClick={() => setLapor(c)}>Lapor selesai</button>
                    )}
                    {c.status === "SELESAI" && isHSE && <>
                      <button className="btn btn-sm btn-ok" disabled={!c.bukti} title={c.bukti ? "" : "Belum ada bukti penyelesaian"}
                        onClick={() => act(c, "verifikasi", { diterima: true })}>Terima</button>{" "}
                      <button className="btn btn-sm" onClick={() => act(c, "verifikasi", { diterima: false, catatan: prompt("Alasan dikembalikan") || "" })}>Kembalikan</button>
                    </>}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {rows.length === 0 && <div className="empty">Tidak ada tindakan perbaikan dengan filter ini.</div>}
      </div>
      {lapor && (
        <BuktiDialog
          judul={`Lapor selesai ${lapor.nomor}`}
          penjelasan={`${lapor.judul}. Unggah foto sesudah perbaikan atau dokumen bukti tindakan (nota, berita acara, daftar hadir, dsb.).`}
          labelFile="Foto / dokumen bukti penyelesaian"
          catatan={{ label: "Apa yang sudah dikerjakan", wajib: true, placeholder: "APAR sudah diisi ulang oleh vendor, tekanan normal." }}
          tombol="Unggah & lapor selesai"
          onBatal={() => setLapor(null)}
          onKirim={async (fd) => { await api(`/capa/${lapor.id}/selesai/`, { method: "POST", body: fd }); setLapor(null); load(); }}
        />
      )}
    </>
  );
}

function CapaForm({ incident, onDone }) {
  const [users, setUsers] = useState([]);
  const [f, setF] = useState({
    judul: "", tindakan: "", pic: "", jenis: "KOREKTIF", prioritas: "SEDANG",
    tenggat: new Date(Date.now() + 7 * 864e5).toISOString().slice(0, 10),
  });
  const [error, setError] = useState(null);
  useEffect(() => { api("/users/", { params: { is_active: true } }).then((d) => setUsers(d.results)); }, []);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    try {
      await api("/capa/", { method: "POST", body: { ...f, sumber_tipe: incident ? "INSIDEN" : "LAINNYA", incident: incident || null } });
      onDone();
    } catch (err) { setError(err); }
  }
  return (
    <form className="panel panel-pad" style={{ marginBottom: 16 }} onSubmit={submit}>
      <ErrorBox error={error} />
      {incident && <p className="muted small" style={{ marginTop: 0 }}>Terhubung ke laporan insiden yang dipilih.</p>}
      <div className="form-grid">
        <Field label="Judul"><input value={f.judul} onChange={set("judul")} required /></Field>
        <Field label="PIC">
          <select value={f.pic} onChange={set("pic")} required>
            <option value="">Pilih penanggung jawab</option>
            {users.map((u) => <option key={u.id} value={u.id}>{u.nama} ({u.departemen || u.role})</option>)}
          </select>
        </Field>
        <Field label="Jenis">
          <select value={f.jenis} onChange={set("jenis")}><option value="KOREKTIF">Korektif</option><option value="PREVENTIF">Preventif</option></select>
        </Field>
        <Field label="Prioritas">
          <select value={f.prioritas} onChange={set("prioritas")}><option>RENDAH</option><option>SEDANG</option><option>TINGGI</option></select>
        </Field>
        <Field label="Tenggat"><input type="date" value={f.tenggat} onChange={set("tenggat")} required /></Field>
      </div>
      <Field label="Uraian tindakan"><textarea value={f.tindakan} onChange={set("tindakan")} required /></Field>
      <button className="btn btn-primary">Simpan CAPA</button>
    </form>
  );
}
