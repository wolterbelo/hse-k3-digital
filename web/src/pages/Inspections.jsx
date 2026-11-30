import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { ErrorBox } from "../components/ui";
import { TIPE_INSPEKSI, fmtDateTime } from "../labels";

const skorColor = (s) => (s >= 85 ? "var(--hijau)" : s >= 70 ? "var(--oranye)" : "var(--merah)");

export default function Inspections() {
  const { isHSE } = useAuth();
  const [rows, setRows] = useState([]);
  const [tipe, setTipe] = useState("");
  const [open, setOpen] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api("/inspections/", { params: { tipe, ordering: "-tanggal" } }).then((d) => setRows(d.results)).catch(setError);
  }, [tipe]);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Inspeksi K3</h1>
          <p>Setiap item tidak sesuai otomatis menjadi tindakan perbaikan (CAPA) dengan tenggat 7 hari.</p>
        </div>
        {isHSE && <Link to="/inspeksi/baru" className="btn btn-primary">Mulai inspeksi</Link>}
      </div>
      <div className="filters">
        <select value={tipe} onChange={(e) => setTipe(e.target.value)} aria-label="Tipe">
          <option value="">Semua tipe</option>
          {Object.entries(TIPE_INSPEKSI).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
      </div>
      <ErrorBox error={error} />
      <div className="panel table-wrap">
        <table className="tbl">
          <thead><tr><th>Nomor</th><th>Inspeksi</th><th>Tanggal</th><th>Temuan</th><th style={{ textAlign: "right" }}>Skor</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <FragmentRow key={r.id} r={r} open={open === r.id} toggle={() => setOpen(open === r.id ? null : r.id)} />
            ))}
          </tbody>
        </table>
        {rows.length === 0 && <div className="empty">Belum ada inspeksi.</div>}
      </div>
    </>
  );
}

function FragmentRow({ r, open, toggle }) {
  return (
    <>
      <tr className="clickable" onClick={toggle} aria-expanded={open}>
        <td className="num">{r.nomor}</td>
        <td><div style={{ fontWeight: 600 }}>{TIPE_INSPEKSI[r.tipe]}</div><div className="muted small">{r.lokasi}, oleh {r.inspektur_nama}</div></td>
        <td className="small">{fmtDateTime(r.tanggal)}</td>
        <td>{r.jumlah_temuan}</td>
        <td className="num" style={{ textAlign: "right", fontSize: 20, color: skorColor(+r.skor) }}>{(+r.skor).toFixed(0)}%</td>
      </tr>
      {open && (
        <tr>
          <td colSpan={5} style={{ background: "#fafbf9" }}>
            {r.checklist_json.map((c, i) => (
              <div key={i} style={{ display: "flex", gap: 10, padding: "4px 0" }}>
                <span className={`badge badge-${c.hasil === "SESUAI" ? "ok" : c.hasil === "NA" ? "mute" : "danger"}`} style={{ minWidth: 92, textAlign: "center" }}>
                  {c.hasil === "SESUAI" ? "Sesuai" : c.hasil === "NA" ? "Tidak berlaku" : "Tidak sesuai"}
                </span>
                <span>{c.item}{c.catatan && <span className="muted">, {c.catatan}</span>}</span>
              </div>
            ))}
            {r.catatan && <p className="small">{r.catatan}</p>}
            <Link className="btn btn-sm" to={`/cetak/inspeksi/${r.id}`} target="_blank" style={{ marginTop: 8 }}>Cetak checklist</Link>
          </td>
        </tr>
      )}
    </>
  );
}
