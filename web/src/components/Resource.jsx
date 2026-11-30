// Halaman daftar + formulir serbaguna untuk modul K3.
// Satu modul cukup mendefinisikan kolom tabel (columns) dan isian formulir (fields).
//
// Jenis isian (type): text, textarea, number, date, datetime, time, select, user, bool, file, tags, rows, note
// - select : options = { NILAI: "Label" }
// - user   : pilih karyawan dari /api/users/
// - tags   : daftar teks dipisah koma -> dikirim sebagai array
// - rows   : tabel isian berulang, columns = [{ key, label, type, options, width }]
// - file   : diunggah terpisah setelah data tersimpan (multipart).
//            Dengan simpanSekaligus, data + file dikirim dalam SATU permintaan (wajib bila server
//            mensyaratkan file untuk perubahan status, mis. dokumen SMK3 dicabut / direvisi).
//            wajibJika(form, dataLama) -> teks alasan bila file wajib diunggah untuk perubahan ini.
import { Fragment, useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { ErrorBox, Field } from "./ui";

// ---------- daftar karyawan (dipakai bersama semua formulir) ----------
let usersPromise = null;
export function useUsers() {
  const [users, setUsers] = useState([]);
  useEffect(() => {
    usersPromise = usersPromise || api("/users/", { params: { is_active: true, page_size: 500 } }).then((d) => d.results || d);
    usersPromise.then(setUsers).catch(() => { usersPromise = null; });
  }, []);
  return users;
}

// ---------- konversi tanggal ----------
const pad = (n) => String(n).padStart(2, "0");
export function toLocalInput(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}
export const today = () => toLocalInput(new Date().toISOString()).slice(0, 10);
export const nowLocal = () => toLocalInput(new Date().toISOString());
export const addDays = (n) => toLocalInput(new Date(Date.now() + n * 864e5).toISOString()).slice(0, 10);

function toForm(fields, data) {
  const f = {};
  for (const fd of fields) {
    if (fd.type === "note") continue;
    let v = data?.[fd.key];
    if (fd.type === "datetime") v = toLocalInput(v);
    if (fd.type === "time" && v) v = String(v).slice(0, 5);
    if (fd.type === "tags") v = Array.isArray(v) ? v.join(", ") : v || "";
    if (fd.type === "rows") v = Array.isArray(v) ? v.map((r) => ({ ...r })) : [];
    if (fd.type === "bool") v = !!v;
    if (fd.type === "file") v = null;
    if (v == null && !["bool", "file"].includes(fd.type)) v = "";
    f[fd.key] = v;
  }
  return f;
}

function toPayload(fields, f) {
  const out = {};
  for (const fd of fields) {
    if (["note", "file"].includes(fd.type) || fd.readOnly) continue;
    let v = f[fd.key];
    if (fd.type === "datetime") v = v ? new Date(v).toISOString() : null;
    else if (fd.type === "tags") v = String(v || "").split(",").map((s) => s.trim()).filter(Boolean);
    else if (fd.type === "rows") {
      v = (v || []).map((r) => {
        const row = { ...r };
        for (const c of fd.columns) if (c.type === "number" || c.type === "int") {
          row[c.key] = row[c.key] === "" || row[c.key] == null ? null : Number(row[c.key]);
        } else if (c.type === "user" && row[c.key] === "") row[c.key] = null;
        return row;
      });
    } else if (["number", "date", "time", "user", "select"].includes(fd.type) && v === "") v = null;
    out[fd.key] = v;
  }
  return out;
}

// ---------- satu isian ----------
function Input({ fd, value, onChange, users, disabled }) {
  const common = { value: value ?? "", disabled, required: fd.required, onChange: (e) => onChange(e.target.value) };
  switch (fd.type) {
    case "textarea": return <textarea {...common} rows={fd.rows || (fd.inRow ? 2 : 3)} placeholder={fd.placeholder} />;
    case "number": return <input type="number" step={fd.step || "any"} min={fd.min} max={fd.max} {...common} />;
    case "date": return <input type="date" {...common} />;
    case "datetime": return <input type="datetime-local" {...common} />;
    case "time": return <input type="time" {...common} />;
    case "bool":
      return <input type="checkbox" style={{ width: "auto" }} checked={!!value} disabled={disabled}
        onChange={(e) => onChange(e.target.checked)} />;
    case "select":
      return (
        <select {...common}>
          {!fd.required && <option value="">-</option>}
          {fd.required && value === "" && <option value="">Pilih...</option>}
          {Object.entries(fd.options).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
        </select>
      );
    case "user":
      return (
        <select {...common}>
          <option value="">{fd.required ? "Pilih karyawan..." : "-"}</option>
          {users.map((u) => <option key={u.id} value={u.id}>{u.nama}{u.departemen ? ` (${u.departemen})` : ""}</option>)}
        </select>
      );
    case "file":
      return <input type="file" accept={fd.accept} disabled={disabled} onChange={(e) => onChange(e.target.files[0] || null)} />;
    default: return <input type="text" placeholder={fd.placeholder} {...common} />;
  }
}

function RowsEditor({ fd, value, onChange, users, disabled }) {
  const rows = value || [];
  const set = (i, k, v) => onChange(rows.map((r, j) => (j === i ? { ...r, [k]: v } : r)));
  const add = () => onChange([...rows, Object.fromEntries(fd.columns.map((c) => [c.key, c.default ?? ""]))]);
  return (
    <div className="rows-editor">
      <div className="table-wrap">
        <table className="tbl tbl-edit">
          <thead>
            <tr>
              <th style={{ width: 34 }}>No</th>
              {fd.columns.map((c) => <th key={c.key} style={{ minWidth: c.width || 140 }}>{c.label}</th>)}
              {fd.extra && <th>{fd.extra.label}</th>}
              {!disabled && <th />}
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i}>
                <td className="num">{i + 1}</td>
                {fd.columns.map((c) => (
                  <td key={c.key}>
                    <Input fd={{ ...c, inRow: true, type: c.type === "int" ? "number" : c.type }} value={r[c.key]} users={users}
                      disabled={disabled} onChange={(v) => set(i, c.key, v)} />
                  </td>
                ))}
                {fd.extra && <td>{fd.extra.render(r)}</td>}
                {!disabled && <td><button type="button" className="btn btn-sm btn-ghost" title="Hapus baris"
                  onClick={() => onChange(rows.filter((_, j) => j !== i))}>Hapus</button></td>}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length === 0 && <div className="muted small" style={{ padding: "8px 0" }}>Belum ada baris.</div>}
      {!disabled && <button type="button" className="btn btn-sm" style={{ marginTop: 8 }} onClick={add}>+ {fd.addLabel || "Tambah baris"}</button>}
    </div>
  );
}

// ---------- formulir ----------
function toFormData(body, files, f) {
  const fdata = new FormData();
  for (const [k, v] of Object.entries(body)) {
    if (v === undefined) continue;
    if (v !== null && typeof v === "object") fdata.append(k, JSON.stringify(v));
    else fdata.append(k, v === null ? "" : String(v));
  }
  files.forEach((fd) => fdata.append(fd.key, f[fd.key]));
  return fdata;
}

export function ResourceForm({ endpoint, fields, data, defaults, onDone, onCancel, canDelete, readOnly, submitLabel, url, simpanSekaligus }) {
  const users = useUsers();
  const [f, setF] = useState(() => toForm(fields, data || (typeof defaults === "function" ? defaults() : defaults) || {}));
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const set = (k) => (v) => setF((prev) => ({ ...prev, [k]: v }));
  const formRef = useRef(null);
  useEffect(() => { if (error) formRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }, [error]);

  async function submit(e) {
    e.preventDefault();
    const kurang = fields.find((fd) => fd.type === "file" && !f[fd.key] && fd.wajibJika?.(f, data));
    if (kurang) {
      setError(new Error(`${kurang.wajibJika(f, data)} Pilih file pada isian "${kurang.label}". Data belum disimpan.`));
      return;
    }
    setBusy(true); setError(null);
    try {
      const body = toPayload(fields, f);
      const files = fields.filter((fd) => fd.type === "file" && f[fd.key]);
      const target = url || (data?.id ? `${endpoint}${data.id}/` : null);
      if (simpanSekaligus && files.length) {
        const saved = await api(target || endpoint, { method: target ? "PATCH" : "POST", body: toFormData(body, files, f) });
        onDone(saved);
        return;
      }
      let saved = target
        ? await api(target, { method: "PATCH", body })
        : await api(endpoint, { method: "POST", body });
      if (files.length) {
        const fdata = new FormData();
        files.forEach((fd) => fdata.append(fd.key, f[fd.key]));
        saved = await api(`${endpoint}${saved.id}/`, { method: "PATCH", body: fdata });
      }
      onDone(saved);
    } catch (err) { setError(err); } finally { setBusy(false); }
  }

  async function remove() {
    if (!confirm("Hapus data ini? Tindakan ini tidak bisa dibatalkan.")) return;
    try { await api(`${endpoint}${data.id}/`, { method: "DELETE" }); onDone(null); } catch (err) { setError(err); }
  }

  return (
    <form ref={formRef} className="panel panel-pad form-panel" onSubmit={submit}>
      <ErrorBox error={error} />
      <div className="form-grid">
        {fields.map((fd) => {
          if (fd.showIf && !fd.showIf(f)) return null;
          if (fd.type === "note") return <p key={fd.label} className="muted small form-note">{fd.label}</p>;
          const wide = fd.full || ["textarea", "rows"].includes(fd.type);
          const alasanWajib = fd.type === "file" && !readOnly ? fd.wajibJika?.(f, data) : null;
          const cur = fd.type === "file" && data?.[fd.key]
            ? <a href={data[fd.key]} target="_blank" rel="noreferrer">Lihat file saat ini</a> : null;
          return (
            <div key={fd.key} className={wide ? "span-2" : ""}>
              <Field label={`${fd.label}${fd.required || alasanWajib ? " *" : ""}`} hint={alasanWajib || fd.hint}>
                {fd.type === "rows"
                  ? <RowsEditor fd={fd} value={f[fd.key]} onChange={set(fd.key)} users={users} disabled={readOnly} />
                  : <Input fd={fd} value={f[fd.key]} onChange={set(fd.key)} users={users} disabled={readOnly || fd.readOnly} />}
              </Field>
              {cur && <div className="small" style={{ marginTop: -8, marginBottom: 12 }}>{cur}</div>}
            </div>
          );
        })}
      </div>
      <div className="form-actions">
        {!readOnly && <button className="btn btn-primary" disabled={busy}>{busy ? "Menyimpan..." : submitLabel || "Simpan"}</button>}
        {onCancel && <button type="button" className="btn" onClick={onCancel}>{readOnly ? "Tutup" : "Batal"}</button>}
        {canDelete && data?.id && !readOnly && <button type="button" className="btn btn-ghost danger-text" onClick={remove}>Hapus</button>}
      </div>
    </form>
  );
}

// ---------- halaman daftar ----------
export default function ResourcePage({
  title, desc, endpoint, columns, fields, defaults, newLabel = "Tambah", filters = [], params = {},
  canWrite, rowActions, printDoc, top, searchable = true, emptyText = "Belum ada data.", ordering,
  headExtra, readOnlyView = true, canEditRow, simpanSekaligus,
}) {
  const { isHSE } = useAuth();
  const writable = canWrite ?? isHSE;
  // canEditRow(row): izin per baris (mis. pembuat boleh mengubah miliknya sendiri). Bawaan = sama dengan writable.
  const rowWritable = (r) => (canEditRow ? canEditRow(r) : writable);
  const [rows, setRows] = useState([]);
  const [count, setCount] = useState(0);
  const [page, setPage] = useState(1);
  const [q, setQ] = useState("");
  const [sp] = useSearchParams();
  const [flt, setFlt] = useState(() => Object.fromEntries(filters.filter((fl) => sp.get(fl.key)).map((fl) => [fl.key, sp.get(fl.key)])));
  const [editing, setEditing] = useState(null); // null | "new" | row
  const [viewOnly, setViewOnly] = useState(false);
  const [error, setError] = useState(null);
  const [tick, setTick] = useState(0);
  const reload = () => setTick((t) => t + 1);

  useEffect(() => {
    api(endpoint, { params: { ...params, ...flt, search: q, page, ordering } })
      .then((d) => { setRows(d.results || d); setCount(d.count ?? (d.results || d).length); })
      .catch(setError);
  }, [endpoint, q, page, tick, JSON.stringify(flt), JSON.stringify(params)]);

  const open = (row, ro = false) => { setEditing(row); setViewOnly(ro); window.scrollTo({ top: 0, behavior: "smooth" }); };
  const pages = Math.max(1, Math.ceil(count / 50));

  return (
    <>
      <div className="page-head">
        <div>
          <h1>{title}</h1>
          {desc && <p>{desc}</p>}
        </div>
        <div className="head-actions">
          {headExtra}
          {printDoc && <Link className="btn" to={`/cetak/${printDoc}/kosong`} target="_blank">Formulir kosong</Link>}
          {writable && fields && <button className="btn btn-primary" onClick={() => open(editing === "new" ? null : "new")}>
            {editing === "new" ? "Tutup formulir" : newLabel}
          </button>}
        </div>
      </div>

      {editing && (
        <ResourceForm key={editing === "new" ? "new" : editing.id} endpoint={endpoint} fields={fields}
          data={editing === "new" ? null : editing} defaults={defaults}
          canDelete={editing === "new" ? writable : rowWritable(editing)} readOnly={viewOnly} simpanSekaligus={simpanSekaligus}
          onCancel={() => setEditing(null)} onDone={() => { setEditing(null); reload(); }} />
      )}

      {typeof top === "function" ? top(reload, tick) : top}

      {(searchable || filters.length > 0) && (
        <div className="filters">
          {searchable && <input type="search" placeholder="Cari..." value={q} aria-label="Cari"
            onChange={(e) => { setQ(e.target.value); setPage(1); }} />}
          {filters.map((fl) => (
            <select key={fl.key} value={flt[fl.key] || ""} aria-label={fl.label}
              onChange={(e) => { setFlt({ ...flt, [fl.key]: e.target.value }); setPage(1); }}>
              <option value="">{fl.label}: semua</option>
              {Object.entries(fl.options).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
            </select>
          ))}
        </div>
      )}
      <ErrorBox error={error} />
      <div className="panel table-wrap">
        <table className="tbl">
          <thead>
            <tr>{columns.map((c) => <th key={c.label}>{c.label}</th>)}<th /></tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                {columns.map((c) => (
                  <td key={c.label} className={c.className}>{c.render ? c.render(r) : r[c.key] ?? "-"}</td>
                ))}
                <td className="row-actions">
                  {rowActions && <Fragment>{rowActions(r, reload)}</Fragment>}
                  {printDoc && <Link className="btn btn-sm" to={`/cetak/${printDoc}/${r.id}`} target="_blank">Cetak</Link>}
                  {fields && (rowWritable(r)
                    ? <button className="btn btn-sm" onClick={() => open(r)}>Ubah</button>
                    : readOnlyView && <button className="btn btn-sm" onClick={() => open(r, true)}>Lihat</button>)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length === 0 && <div className="empty">{emptyText}</div>}
      </div>
      {pages > 1 && (
        <div className="pager">
          <button className="btn btn-sm" disabled={page <= 1} onClick={() => setPage(page - 1)}>Sebelumnya</button>
          <span className="small muted">Halaman {page} dari {pages} ({count} data)</span>
          <button className="btn btn-sm" disabled={page >= pages} onClick={() => setPage(page + 1)}>Berikutnya</button>
        </div>
      )}
    </>
  );
}

export function Tabs({ tabs, value, onChange }) {
  return (
    <div className="tabs" role="tablist">
      {tabs.map(([k, l]) => (
        <button key={k} role="tab" aria-selected={value === k} className={value === k ? "on" : ""} onClick={() => onChange(k)}>{l}</button>
      ))}
    </div>
  );
}
