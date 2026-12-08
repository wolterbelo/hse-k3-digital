import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { api } from "../api";
import { Badge, ErrorBox } from "../components/ui";
import { KATEGORI, KEPARAHAN, STATUS_INSIDEN, fmtDateTime } from "../labels";
import { BadgeLapor } from "../components/Pelaporan";

export default function Incidents() {
  const [sp, setSp] = useSearchParams();
  const [rows, setRows] = useState(null);
  const [count, setCount] = useState(0);
  const [error, setError] = useState(null);
  const nav = useNavigate();
  const status = sp.get("status") || "";
  const kategori = sp.get("kategori") || "";
  const search = sp.get("q") || "";

  useEffect(() => {
    const params = { search, ordering: "-waktu_kejadian" };
    if (status) params[status.includes(",") ? "status__in" : "status"] = status;
    if (kategori) params.kategori = kategori;
    api("/incidents/", { params })
      .then((d) => { setRows(d.results); setCount(d.count); })
      .catch(setError);
  }, [status, kategori, search]);

  const set = (k, v) => { const n = new URLSearchParams(sp); v ? n.set(k, v) : n.delete(k); setSp(n); };

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Laporan insiden & bahaya</h1>
          <p>{count} laporan. Klik baris untuk melihat detail, foto, dan status tindak lanjut.</p>
        </div>
        <Link to="/insiden/baru" className="btn btn-primary">Buat laporan</Link>
      </div>
      <div className="filters">
        <input placeholder="Cari judul, nomor, lokasi" defaultValue={search}
          onKeyDown={(e) => e.key === "Enter" && set("q", e.target.value)} aria-label="Cari" />
        <select value={status} onChange={(e) => set("status", e.target.value)} aria-label="Status">
          <option value="">Semua status</option>
          {Object.entries(STATUS_INSIDEN).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
        <select value={kategori} onChange={(e) => set("kategori", e.target.value)} aria-label="Kategori">
          <option value="">Semua kategori</option>
          {Object.entries(KATEGORI).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
      </div>
      <ErrorBox error={error} />
      <div className="panel table-wrap">
        <table className="tbl">
          <thead>
            <tr><th>Nomor</th><th>Laporan</th><th>Kategori</th><th>Keparahan</th><th>Waktu</th><th>Pelaporan</th><th>Status</th></tr>
          </thead>
          <tbody>
            {rows?.map((r) => (
              <tr key={r.id} className="clickable" onClick={() => nav(`/insiden/${r.id}`)}>
                <td className="num">{r.nomor}</td>
                <td>
                  <div style={{ fontWeight: 600 }}>{r.judul}</div>
                  <div className="muted small">{r.lokasi || "-"}, dilaporkan {r.pelapor_nama}</div>
                </td>
                <td>{KATEGORI[r.kategori]}</td>
                <td><Badge value={r.tingkat_keparahan} label={KEPARAHAN[r.tingkat_keparahan]} /></td>
                <td className="small">{fmtDateTime(r.waktu_kejadian)}</td>
                <td><BadgeLapor p={r.pelaporan} status={r.status} /></td>
                <td><Badge value={r.status} label={STATUS_INSIDEN[r.status]} /></td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows && rows.length === 0 && (
          <div className="empty">Tidak ada laporan dengan filter ini. Ubah filter atau buat laporan baru.</div>
        )}
        {!rows && !error && <div className="empty">Memuat...</div>}
      </div>
    </>
  );
}
