// Limbah B3: neraca, logbook masuk/keluar, dan daftar jenis limbah (PP No. 22 Tahun 2021)
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../api";
import ResourcePage, { Tabs, today } from "../../components/Resource";
import { Badge } from "../../components/ui";
import { ARAH_LIMBAH, STATUS_LIMBAH, fmtDate, fmtNum } from "../../labels";

export default function Limbah() {
  const [tab, setTab] = useState("log");
  return (
    <>
      <Tabs tabs={[["log", "Neraca & logbook"], ["jenis", "Jenis limbah"]]} value={tab} onChange={setTab} />
      {tab === "log" ? <Logbook /> : <JenisLimbah />}
    </>
  );
}

function Neraca({ tick }) {
  const [rows, setRows] = useState([]);
  useEffect(() => { api("/limbah/log/neraca/").then(setRows).catch(() => {}); }, [tick]);
  return (
    <section className="panel" style={{ marginBottom: 16 }}>
      <div className="panel-head">
        <h2>Neraca limbah B3 di TPS</h2>
        <Link className="btn btn-sm" to="/cetak/limbah/semester" target="_blank">Cetak logbook & neraca</Link>
      </div>
      <div className="table-wrap">
        <table className="tbl">
          <thead><tr><th>Kode</th><th>Jenis</th><th>Masuk</th><th>Keluar</th><th>Sisa di TPS</th><th>Masuk tertua</th><th>Batas simpan</th><th>Status</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.jenis}>
                <td className="num">{r.kode}</td><td>{r.nama}</td>
                <td>{fmtNum(r.masuk, 1)} {r.satuan}</td><td>{fmtNum(r.keluar, 1)} {r.satuan}</td>
                <td><b>{fmtNum(r.sisa, 1)} {r.satuan}</b></td>
                <td>{fmtDate(r.masuk_tertua)}</td>
                <td>{fmtDate(r.batas_simpan)}<div className="muted small">{r.masa_simpan_hari} hari</div></td>
                <td><Badge value={r.status} label={STATUS_LIMBAH[r.status]} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="muted small panel-pad" style={{ margin: 0 }}>
        Sisa dihitung masuk dikurangi keluar; batas simpan dihitung dari limbah tertua yang belum diserahkan (FIFO).
        Atur lama simpan per jenis sesuai PP 22/2021 dan persetujuan lingkungan perusahaan di tab Jenis limbah.
      </p>
    </section>
  );
}

function Logbook() {
  const [jenis, setJenis] = useState({});
  useEffect(() => {
    api("/limbah/jenis/", { params: { aktif: true } }).then((d) => setJenis(Object.fromEntries(d.map((j) => [j.id, `${j.kode} - ${j.nama} (${j.satuan})`]))));
  }, []);
  return (
    <ResourcePage
      title="Logbook limbah B3"
      desc="Catat setiap limbah yang masuk TPS dan setiap penyerahan ke pengangkut/pengolah berizin beserta nomor manifest."
      endpoint="/limbah/log/" newLabel="Catat limbah"
      top={(_, tick) => <Neraca tick={tick} />}
      filters={[{ key: "arah", label: "Arah", options: ARAH_LIMBAH }, { key: "jenis", label: "Jenis", options: jenis }]}
      defaults={() => ({ arah: "MASUK", tanggal: today() })}
      columns={[
        { label: "Tanggal", render: (r) => fmtDate(r.tanggal) },
        { label: "Jenis", render: (r) => <><b>{r.jenis_kode}</b> {r.jenis_nama}</> },
        { label: "Arah", render: (r) => <Badge value={r.arah} label={ARAH_LIMBAH[r.arah]} /> },
        { label: "Jumlah", render: (r) => `${fmtNum(r.jumlah, 1)} ${r.satuan}` },
        { label: "Sumber / tujuan", render: (r) => (r.arah === "MASUK" ? r.sumber : r.tujuan) || "-" },
        { label: "Manifest", render: (r) => r.no_manifest || "-" },
      ]}
      fields={[
        { key: "jenis", label: "Jenis limbah", type: "select", options: jenis, required: true },
        { key: "arah", label: "Arah", type: "select", options: ARAH_LIMBAH, required: true },
        { key: "tanggal", label: "Tanggal", type: "date", required: true },
        { key: "jumlah", label: "Jumlah", type: "number", min: 0, required: true },
        { key: "sumber", label: "Sumber / asal limbah", showIf: (f) => f.arah === "MASUK" },
        { key: "kemasan", label: "Kemasan", placeholder: "Drum 200 L, jumbo bag" },
        { key: "tujuan", label: "Pengangkut / pengolah berizin", required: true, showIf: (f) => f.arah === "KELUAR" },
        { key: "no_manifest", label: "No. manifest / festronik", showIf: (f) => f.arah === "KELUAR" },
        { key: "catatan", label: "Catatan", type: "textarea", rows: 2 },
      ]}
    />
  );
}

function JenisLimbah() {
  return (
    <ResourcePage
      title="Jenis limbah B3"
      desc="Kode limbah mengikuti Lampiran IX PP 22/2021. Isi lama simpan maksimum sesuai ketentuan untuk jumlah & kategori limbah Anda."
      endpoint="/limbah/jenis/" newLabel="Tambah jenis" searchable={false}
      defaults={() => ({ satuan: "kg", masa_simpan_hari: 90, aktif: true })}
      columns={[
        { label: "Kode", key: "kode", className: "num" },
        { label: "Nama", key: "nama" },
        { label: "Kategori", key: "kategori" },
        { label: "Satuan", key: "satuan" },
        { label: "Lama simpan", render: (r) => `${r.masa_simpan_hari} hari` },
        { label: "Aktif", render: (r) => (r.aktif ? "Ya" : "Tidak") },
      ]}
      fields={[
        { key: "kode", label: "Kode limbah", required: true, placeholder: "B105d" },
        { key: "nama", label: "Nama", required: true },
        { key: "kategori", label: "Kategori bahaya", placeholder: "1 / 2" },
        { key: "karakteristik", label: "Karakteristik", type: "select", options: { MUDAH_MELEDAK: "Mudah meledak", MUDAH_MENYALA: "Mudah menyala", REAKTIF: "Reaktif", INFEKSIUS: "Infeksius", KOROSIF: "Korosif", BERACUN: "Beracun" } },
        { key: "satuan", label: "Satuan", required: true },
        { key: "masa_simpan_hari", label: "Lama simpan maksimum (hari)", type: "number", min: 1, required: true },
        { key: "aktif", label: "Aktif", type: "bool" },
      ]}
    />
  );
}
