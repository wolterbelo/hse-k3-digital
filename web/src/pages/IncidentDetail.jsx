import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { BUKTI_ACCEPT, LinkBukti, cekBerkas } from "../components/Bukti";
import IncidentMap from "../components/IncidentMap";
import PelaporanPanel from "../components/Pelaporan";
import { Badge, ErrorBox, Field } from "../components/ui";
import { KATEGORI, KEPARAHAN, STATUS_CAPA, STATUS_INSIDEN, fmtDate, fmtDateTime } from "../labels";

export default function IncidentDetail() {
  const { id } = useParams();
  const { isHSE } = useAuth();
  const [inc, setInc] = useState(null);
  const [capa, setCapa] = useState([]);
  const [error, setError] = useState(null);

  const load = () => {
    api(`/incidents/${id}/`).then(setInc).catch(setError);
    api("/capa/", { params: { incident: id } }).then((d) => setCapa(d.results)).catch(() => {});
  };
  useEffect(load, [id]);

  if (error) return <ErrorBox error={error} />;
  if (!inc) return <div className="muted">Memuat...</div>;

  return (
    <>
      <div className="page-head">
        <div>
          <Link to="/insiden" className="small">Kembali ke daftar</Link>
          <h1 style={{ marginTop: 4 }}>{inc.judul}</h1>
          <p>
            {inc.nomor}, dilaporkan {inc.pelapor_nama} pada {fmtDateTime(inc.created_at)}
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
          <Link className="btn btn-sm" to={`/cetak/investigasi/${inc.id}`} target="_blank">Cetak laporan investigasi</Link>
          {(inc.pelaporan?.wajib_lapor || ["FIRST_AID", "MEDICAL", "LTI", "FATALITY", "FIRE"].includes(inc.kategori)) &&
            <Link className="btn btn-sm" to={`/cetak/laporan-kecelakaan/${inc.id}`} target="_blank">Laporan kecelakaan (3 KK2 A)</Link>}
          <Badge value={inc.tingkat_keparahan} label={`Keparahan ${KEPARAHAN[inc.tingkat_keparahan].toLowerCase()}`} />
          <Badge value={inc.status} label={STATUS_INSIDEN[inc.status]} />
        </div>
      </div>

      <div className="grid" style={{ gridTemplateColumns: "1.4fr 1fr", alignItems: "start" }}>
        <div className="grid">
          <section className="panel panel-pad">
            <dl className="form-grid" style={{ margin: 0 }}>
              <Info k="Kategori" v={KATEGORI[inc.kategori]} />
              <Info k="Waktu kejadian" v={fmtDateTime(inc.waktu_kejadian)} />
              <Info k="Lokasi" v={inc.lokasi || "-"} />
              <Info k="Koordinat GPS" v={inc.latitude ? `${(+inc.latitude).toFixed(5)}, ${(+inc.longitude).toFixed(5)}` : "-"} />
              {inc.nama_korban && <Info k="Korban" v={inc.nama_korban} />}
              {inc.hari_hilang > 0 && <Info k="Hari kerja hilang" v={inc.hari_hilang} />}
            </dl>
            <h3 style={{ margin: "8px 0 4px" }}>Kronologi</h3>
            <p style={{ marginTop: 0, whiteSpace: "pre-line" }}>{inc.deskripsi}</p>
            {inc.akar_masalah && (<><h3 style={{ margin: "8px 0 4px" }}>Akar masalah</h3><p style={{ marginTop: 0 }}>{inc.akar_masalah}</p></>)}
            <h3 style={{ margin: "12px 0 8px" }}>Foto ({inc.foto.length})</h3>
            {inc.foto.length ? (
              <div className="photos">
                {inc.foto.map((f) => <a key={f.id} href={f.file} target="_blank" rel="noreferrer"><img src={f.file} alt={f.keterangan || "Foto laporan"} /></a>)}
              </div>
            ) : <p className="muted small">Belum ada foto.</p>}
            <PhotoUpload id={inc.id} onDone={load} />
          </section>

          {inc.latitude && (
            <section className="panel panel-pad"><IncidentMap points={[inc]} height={260} /></section>
          )}

          <section className="panel">
            <div className="panel-head">
              <h2>Tindakan perbaikan</h2>
              {isHSE && <Link className="btn btn-sm" to={`/capa?baru=1&incident=${inc.id}`}>Tambah CAPA</Link>}
            </div>
            {capa.length === 0 ? <div className="empty">Belum ada tindakan perbaikan untuk laporan ini.</div> : (
              <table className="tbl"><tbody>
                {capa.map((c) => (
                  <tr key={c.id}>
                    <td className="num">{c.nomor}</td>
                    <td>{c.judul}<div className="muted small">PIC {c.pic_nama}, tenggat {fmtDate(c.tenggat)}</div></td>
                    <td><Badge value={c.status} label={STATUS_CAPA[c.status]} /></td>
                  </tr>
                ))}
              </tbody></table>
            )}
          </section>
        </div>

        <div className="grid">
          <PelaporanPanel inc={inc} isHSE={isHSE} onDone={setInc} />
          {inc.status === "SELESAI" && (
            <section className="panel panel-pad bukti-ringkas">
              <b>Bukti penutupan</b>
              <div><LinkBukti url={inc.bukti_penutupan} label="Lihat laporan investigasi / berita acara"
                kosong="Ditutup sebelum aturan bukti berlaku (tanpa file)" /></div>
            </section>
          )}
          {isHSE && <VerifyForm key={inc.status} inc={inc} onDone={setInc} />}
          <section className="panel panel-pad">
            <h2 style={{ marginBottom: 12 }}>Riwayat</h2>
            <ul className="timeline">
              {inc.log.map((l) => (
                <li key={l.id}>
                  <b>{STATUS_INSIDEN[l.ke_status] || l.ke_status}</b>
                  <div className="small muted">{l.oleh_nama}, {fmtDateTime(l.created_at)}</div>
                  {l.catatan && <div className="small">{l.catatan}</div>}
                </li>
              ))}
            </ul>
          </section>
        </div>
      </div>
    </>
  );
}

function Info({ k, v }) {
  return <div style={{ marginBottom: 10 }}><dt className="muted small">{k}</dt><dd style={{ margin: 0, fontWeight: 600 }}>{v}</dd></div>;
}

function VerifyForm({ inc, onDone }) {
  const [form, setForm] = useState({
    status: inc.status === "DILAPORKAN" ? "DIVERIFIKASI" : inc.status,
    catatan: "", tingkat_keparahan: inc.tingkat_keparahan, kategori: inc.kategori,
    hari_hilang: inc.hari_hilang, akar_masalah: inc.akar_masalah,
  });
  const [error, setError] = useState(null);
  const [saved, setSaved] = useState(false);
  const [bukti, setBukti] = useState(null);
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  // menutup laporan (SELESAI) wajib melampirkan laporan investigasi / berita acara penutupan
  const perluBukti = form.status === "SELESAI" && inc.status !== "SELESAI";

  async function submit(e) {
    e.preventDefault();
    setError(null);
    const isi = { ...form, hari_hilang: +form.hari_hilang || 0 };
    let body = isi;
    if (perluBukti) {
      const salah = cekBerkas(bukti);
      if (salah) { setError(new Error(`Laporan belum bisa ditutup: ${salah}`)); return; }
      body = new FormData();
      Object.entries(isi).forEach(([k, v]) => body.append(k, v ?? ""));
      body.append("bukti", bukti);
    }
    setBusy(true);
    try {
      onDone(await api(`/incidents/${inc.id}/verifikasi/`, { method: "POST", body }));
      setSaved(true);
    } catch (err) { setError(err); } finally { setBusy(false); }
  }

  return (
    <form className="panel panel-pad" onSubmit={submit}>
      <h2 style={{ marginBottom: 12 }}>Tindak lanjut HSE</h2>
      <ErrorBox error={error} />
      {saved && <div className="alert alert-ok">Status diperbarui dan pelapor sudah diberi tahu.</div>}
      <Field label="Status baru">
        <select value={form.status} onChange={set("status")}>
          {["DIVERIFIKASI", "INVESTIGASI", "SELESAI", "DITOLAK"].map((s) => <option key={s} value={s}>{STATUS_INSIDEN[s]}</option>)}
        </select>
      </Field>
      <div className="form-grid">
        <Field label="Kategori">
          <select value={form.kategori} onChange={set("kategori")}>
            {Object.entries(KATEGORI).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </Field>
        <Field label="Keparahan">
          <select value={form.tingkat_keparahan} onChange={set("tingkat_keparahan")}>
            {Object.entries(KEPARAHAN).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </Field>
      </div>
      {["LTI", "FATALITY", "MEDICAL"].includes(form.kategori) && (
        <Field label="Hari kerja hilang"><input type="number" min="0" value={form.hari_hilang} onChange={set("hari_hilang")} /></Field>
      )}
      <Field label="Akar masalah"><textarea value={form.akar_masalah} onChange={set("akar_masalah")} /></Field>
      <Field label="Catatan untuk pelapor"><textarea value={form.catatan} onChange={set("catatan")} placeholder="Terima kasih, sudah ditindaklanjuti..." /></Field>
      {perluBukti && (
        <div className="bukti-wajib">
          <Field label="Bukti penutupan *" hint="Scan laporan investigasi / berita acara penutupan yang sudah ditandatangani. PDF atau foto, maks 10 MB.">
            <input type="file" accept={BUKTI_ACCEPT} onChange={(e) => setBukti(e.target.files[0] || null)} />
          </Field>
          <p className="small">Tanpa file ini status tidak berubah menjadi Selesai.</p>
        </div>
      )}
      <button className="btn btn-primary" disabled={busy || (perluBukti && !bukti)}>
        {busy ? "Menyimpan..." : perluBukti ? "Unggah bukti & tutup laporan" : "Simpan tindak lanjut"}
      </button>
    </form>
  );
}

function PhotoUpload({ id, onDone }) {
  const [busy, setBusy] = useState(false);
  async function upload(e) {
    const files = [...e.target.files];
    if (!files.length) return;
    const fd = new FormData();
    files.forEach((f) => fd.append("file", f));
    setBusy(true);
    try { await api(`/incidents/${id}/foto/`, { method: "POST", body: fd }); onDone(); }
    finally { setBusy(false); e.target.value = ""; }
  }
  return (
    <label className="btn btn-sm" style={{ marginTop: 12 }}>
      {busy ? "Mengunggah..." : "Tambah foto"}
      <input type="file" accept="image/*" multiple onChange={upload} hidden />
    </label>
  );
}
