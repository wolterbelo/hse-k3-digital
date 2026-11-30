import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { ErrorBox, Field } from "../components/ui";
import { TIPE_INSPEKSI } from "../labels";

const OPSI = [
  ["SESUAI", "Sesuai", "on-ok"],
  ["TIDAK_SESUAI", "Tidak sesuai", "on-bad"],
  ["NA", "N/A", "on-na"],
];

export default function InspectionForm() {
  const nav = useNavigate();
  const [templates, setTemplates] = useState([]);
  const [tpl, setTpl] = useState("");
  const [lokasi, setLokasi] = useState("");
  const [catatan, setCatatan] = useState("");
  const [items, setItems] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    api("/checklist-templates/", { params: { aktif: true } }).then((d) => setTemplates(d.results)).catch(setError);
  }, []);

  function pilih(id) {
    setTpl(id);
    const t = templates.find((x) => x.id === id);
    setItems(t ? t.items.map((i) => ({ item: i.item, hasil: "", catatan: "" })) : []);
  }
  const update = (i, patch) => setItems(items.map((x, j) => (j === i ? { ...x, ...patch } : x)));

  const terisi = items.filter((i) => i.hasil).length;
  const sesuai = items.filter((i) => i.hasil === "SESUAI").length;
  const tidak = items.filter((i) => i.hasil === "TIDAK_SESUAI").length;
  const skor = sesuai + tidak ? Math.round((sesuai * 1000) / (sesuai + tidak)) / 10 : 0;

  async function submit(e) {
    e.preventDefault();
    if (terisi < items.length) return setError(new Error(`Masih ada ${items.length - terisi} item yang belum dinilai.`));
    const t = templates.find((x) => x.id === tpl);
    try {
      await api("/inspections/", { method: "POST", body: {
        template: tpl, tipe: t.tipe, lokasi, catatan, tanggal: new Date().toISOString(), checklist_json: items,
      } });
      nav("/inspeksi");
    } catch (err) { setError(err); }
  }

  return (
    <>
      <div className="page-head">
        <div><h1>Inspeksi baru</h1><p>Pilih template, nilai setiap item, lalu simpan.</p></div>
      </div>
      <form className="panel panel-pad" style={{ maxWidth: 860 }} onSubmit={submit}>
        <ErrorBox error={error} />
        <div className="form-grid">
          <Field label="Template checklist">
            <select value={tpl} onChange={(e) => pilih(e.target.value)} required>
              <option value="">Pilih template</option>
              {templates.map((t) => <option key={t.id} value={t.id}>{t.nama} ({TIPE_INSPEKSI[t.tipe]})</option>)}
            </select>
          </Field>
          <Field label="Lokasi"><input value={lokasi} onChange={(e) => setLokasi(e.target.value)} required /></Field>
        </div>

        {items.map((it, i) => (
          <div className="check-row" key={i}>
            <div>
              <div style={{ fontWeight: 500 }}>{it.item}</div>
              {it.hasil === "TIDAK_SESUAI" && (
                <input style={{ marginTop: 6 }} placeholder="Temuan apa? Ini menjadi uraian CAPA"
                  value={it.catatan} onChange={(e) => update(i, { catatan: e.target.value })} />
              )}
            </div>
            <div className="seg" role="group" aria-label={it.item}>
              {OPSI.map(([v, label, cls]) => (
                <button type="button" key={v} className={it.hasil === v ? cls : ""} aria-pressed={it.hasil === v}
                  onClick={() => update(i, { hasil: v })}>{label}</button>
              ))}
            </div>
          </div>
        ))}

        {items.length > 0 && (
          <>
            <p style={{ margin: "14px 0" }}>
              <b>{terisi}/{items.length}</b> item dinilai, skor sementara <b>{skor}%</b>, {tidak} temuan.
            </p>
            <Field label="Catatan umum"><textarea value={catatan} onChange={(e) => setCatatan(e.target.value)} /></Field>
            <button className="btn btn-primary">Simpan inspeksi</button>
          </>
        )}
      </form>
    </>
  );
}
