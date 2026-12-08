// Halaman cetak dokumen standar K3: /cetak/:doc/:id
// id = "kosong" untuk formulir kosong, UUID untuk data tertentu, "2026-2" untuk laporan semester.
// Tekan "Cetak / simpan PDF" lalu pilih printer atau "Simpan sebagai PDF" di dialog browser.
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { DOCS } from "../cetak/docs";
import { byId } from "../cetak/katalog";
import { ErrorBox } from "../components/ui";
import { CAKUPAN_DAFTAR_INDUK, ELEMEN_SMK3 } from "../labels";

const pad = (n) => String(n).padStart(2, "0");
const iso = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const ALL = { page_size: 500 };

export default function Cetak() {
  const { doc, id } = useParams();
  const meta = byId[doc];
  const [prof, setProf] = useState(null);
  const [d, setD] = useState(null);
  const [list, setList] = useState(null);
  const [extra, setExtra] = useState({});
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);
  const now = new Date();
  const [dari, setDari] = useState(iso(new Date(now.getFullYear(), now.getMonth() < 6 ? 0 : 6, 1)));
  const [sampai, setSampai] = useState(iso(now));
  const [semester, setSemester] = useState(id && /^\d{4}-[12]$/.test(id) ? id : `${now.getFullYear()}-${now.getMonth() < 6 ? 1 : 2}`);
  const [kendala, setKendala] = useState("");
  const [saran, setSaran] = useState("");
  const kosong = id === "kosong";
  const [cakupan, setCakupan] = useState(CAKUPAN_DAFTAR_INDUK[id] ? id : "berlaku");
  const [elemenDI, setElemenDI] = useState("");

  useEffect(() => { api("/profil-perusahaan/").then(setProf).catch(setError); }, []);

  useEffect(() => {
    if (!meta) return;
    let alive = true;
    setLoading(true); setError(null);
    (async () => {
      let data = null, rows = null, ex = {};
      if (doc === "laporan-p2k3") {
        const [tahun, sm] = semester.split("-");
        data = await api("/p2k3/laporan/", { params: { tahun, semester: sm } });
      } else if (doc === "limbah") {
        if (!kosong) {
          const r = await api("/limbah/log/", { params: { ...ALL, tanggal__gte: dari, tanggal__lte: sampai, ordering: "tanggal" } });
          rows = r.results;
        }
        ex = { dari, sampai, neraca: kosong ? [] : await api("/limbah/log/neraca/", { params: { sampai } }) };
      } else if (doc === "daftar-induk") {
        if (!kosong) {
          const params = { ...ALL, ordering: "elemen,kode" };
          if (cakupan !== "semua") params.dicabut = false;
          if (elemenDI) params.elemen = elemenDI;
          rows = (await api("/dokumen-smk3/", { params })).results;
          if (cakupan === "tinjau") rows = rows.filter((r) => ["SEGERA_TINJAU", "LEWAT_TINJAU"].includes(r.status));
          if (cakupan === "berlaku") rows = rows.filter((r) => r.status !== "BELUM_ADA");
          if (cakupan === "belum") rows = rows.filter((r) => r.status === "BELUM_ADA");
        }
        ex = { cakupan: CAKUPAN_DAFTAR_INDUK[cakupan], elemen: elemenDI ? ELEMEN_SMK3[elemenDI] : "" };
      } else if (meta.rekap) {
        if (!kosong) {
          rows = /^[0-9a-f-]{36}$/.test(id) ? [await api(`${meta.endpoint}${id}/`)] : (await api(meta.endpoint, { params: ALL })).results;
        }
      } else if (meta.endpoint && !kosong) {
        data = await api(`${meta.endpoint}${id}/`);
        if (doc === "apd") ex.riwayat = (await api("/apd/", { params: { ...ALL, penerima: data.penerima, ordering: "tanggal_serah" } })).results;
        if (doc === "investigasi") ex.capa = (await api("/capa/", { params: { ...ALL, incident: id } })).results;
        if (doc === "notulen-p2k3") {
          const u = await api("/users/", { params: ALL });
          ex.users = Object.fromEntries(u.results.map((x) => [x.id, x.nama]));
        }
      }
      if (alive) { setD(data); setList(rows); setExtra(ex); }
    })().catch((e) => alive && setError(e)).finally(() => alive && setLoading(false));
    return () => { alive = false; };
  }, [doc, id, dari, sampai, semester, cakupan, elemenDI]);

  useEffect(() => {
    if (meta) document.title = `${meta.judul}${d?.nomor ? ` ${d.nomor}` : ""}`;
    return () => { document.title = "HSE K3 Digital"; };
  }, [meta, d]);

  if (!meta) return <div className="content"><ErrorBox error={new Error("Dokumen tidak dikenal.")} /><Link to="/dokumen">Kembali ke pustaka dokumen</Link></div>;
  const Doc = DOCS[doc];
  const tahunList = [0, 1, 2].map((i) => now.getFullYear() - i);

  return (
    <div className="cetak-wrap">
      <div className="cetak-toolbar no-print">
        <Link to="/dokumen" className="btn btn-sm">Pustaka dokumen</Link>
        <b>{meta.judul}</b>
        {meta.periode && !kosong && <>
          <label className="small">Dari <input type="date" value={dari} onChange={(e) => setDari(e.target.value)} /></label>
          <label className="small">Sampai <input type="date" value={sampai} onChange={(e) => setSampai(e.target.value)} /></label>
        </>}
        {doc === "daftar-induk" && !kosong && <>
          <select value={cakupan} onChange={(e) => setCakupan(e.target.value)} aria-label="Cakupan dokumen" style={{ maxWidth: 280 }}>
            {Object.entries(CAKUPAN_DAFTAR_INDUK).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
          <select value={elemenDI} onChange={(e) => setElemenDI(e.target.value)} aria-label="Elemen SMK3" style={{ maxWidth: 240 }}>
            <option value="">Semua elemen</option>
            {Object.entries(ELEMEN_SMK3).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </>}
        {meta.semester && (
          <select value={semester} onChange={(e) => setSemester(e.target.value)} aria-label="Semester">
            {tahunList.flatMap((y) => [2, 1].map((s) => <option key={`${y}-${s}`} value={`${y}-${s}`}>Semester {s} {y}</option>))}
          </select>
        )}
        <span style={{ flex: 1 }} />
        <button className="btn btn-primary btn-sm" onClick={() => window.print()} disabled={loading}>Cetak / simpan PDF</button>
      </div>
      {meta.semester && (
        <div className="cetak-isian no-print">
          <label>D. Hambatan / kendala (ikut tercetak)<textarea value={kendala} onChange={(e) => setKendala(e.target.value)} rows={2} /></label>
          <label>E. Saran / rekomendasi (ikut tercetak)<textarea value={saran} onChange={(e) => setSaran(e.target.value)} rows={2} /></label>
        </div>
      )}
      <ErrorBox error={error} />
      {loading || !prof ? <div className="muted cetak-muat">Menyiapkan dokumen...</div> : (
        <article className={`doc ${meta.lanskap ? "lanskap" : ""}`}>
          <Doc d={d} list={list} prof={prof} meta={meta} extra={{ ...extra, kendala, saran }} />
        </article>
      )}
    </div>
  );
}
