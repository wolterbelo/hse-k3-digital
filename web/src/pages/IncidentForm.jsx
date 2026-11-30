import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { ErrorBox, Field } from "../components/ui";
import { KATEGORI, KEPARAHAN } from "../labels";

const nowLocal = () => {
  const d = new Date();
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
};

export default function IncidentForm() {
  const nav = useNavigate();
  const [form, setForm] = useState({
    kategori: "UNSAFE_CONDITION", tingkat_keparahan: "RENDAH", judul: "", deskripsi: "", lokasi: "",
    waktu_kejadian: nowLocal(), latitude: "", longitude: "", nama_korban: "",
  });
  const [files, setFiles] = useState([]);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  function ambilGPS() {
    navigator.geolocation?.getCurrentPosition(
      (p) => setForm((f) => ({ ...f, latitude: p.coords.latitude.toFixed(7), longitude: p.coords.longitude.toFixed(7) })),
      () => setError(new Error("Lokasi GPS tidak bisa dibaca. Izinkan akses lokasi di browser atau isi manual."))
    );
  }

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const body = { ...form, waktu_kejadian: new Date(form.waktu_kejadian).toISOString() };
      if (!body.latitude) { delete body.latitude; delete body.longitude; }
      const inc = await api("/incidents/", { method: "POST", body });
      if (files.length) {
        const fd = new FormData();
        files.forEach((f) => fd.append("file", f));
        await api(`/incidents/${inc.id}/foto/`, { method: "POST", body: fd });
      }
      nav(`/insiden/${inc.id}`);
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Buat laporan bahaya</h1>
          <p>Tim HSE dan pengawas langsung menerima notifikasi setelah laporan dikirim.</p>
        </div>
      </div>
      <form className="panel panel-pad" style={{ maxWidth: 820 }} onSubmit={submit}>
        <ErrorBox error={error} />
        <div className="form-grid">
          <Field label="Jenis laporan">
            <select value={form.kategori} onChange={set("kategori")}>
              {Object.entries(KATEGORI).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </Field>
          <Field label="Tingkat keparahan">
            <select value={form.tingkat_keparahan} onChange={set("tingkat_keparahan")}>
              {Object.entries(KEPARAHAN).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </Field>
        </div>
        <Field label="Judul singkat"><input value={form.judul} onChange={set("judul")} required maxLength={200} placeholder="Contoh: Kabel panel terkelupas" /></Field>
        <Field label="Apa yang terjadi / apa yang dilihat"><textarea value={form.deskripsi} onChange={set("deskripsi")} required /></Field>
        <div className="form-grid">
          <Field label="Lokasi / area"><input value={form.lokasi} onChange={set("lokasi")} placeholder="Gudang B, dekat rak 3" /></Field>
          <Field label="Waktu kejadian"><input type="datetime-local" value={form.waktu_kejadian} onChange={set("waktu_kejadian")} required /></Field>
          <Field label="Latitude"><input value={form.latitude} onChange={set("latitude")} placeholder="-6.2850000" /></Field>
          <Field label="Longitude"><input value={form.longitude} onChange={set("longitude")} placeholder="107.1700000" /></Field>
        </div>
        <button type="button" className="btn btn-sm" onClick={ambilGPS} style={{ marginBottom: 14 }}>Pakai lokasi saya sekarang</button>
        {["FIRST_AID", "MEDICAL", "LTI", "FATALITY"].includes(form.kategori) && (
          <Field label="Nama korban"><input value={form.nama_korban} onChange={set("nama_korban")} /></Field>
        )}
        <Field label="Foto (boleh lebih dari satu)">
          <input type="file" accept="image/*" multiple onChange={(e) => setFiles([...e.target.files])} />
        </Field>
        <button className="btn btn-primary" disabled={busy}>{busy ? "Mengirim..." : "Kirim laporan"}</button>
      </form>
    </>
  );
}
