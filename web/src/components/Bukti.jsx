// Bukti penutupan: status dokumen baru berubah setelah file / scan bukti diunggah.
// Dipakai PTW (tutup), insiden (selesai), CAPA (selesai), HIRADC & JSA (setujui).
import { useEffect, useRef, useState } from "react";
import { ErrorBox, Field } from "./ui";

export const BUKTI_ACCEPT = "application/pdf,image/*";
const MAKS_MB = 10;

export function cekBerkas(f) {
  if (!f) return "Pilih file scan / foto / PDF terlebih dahulu.";
  if (f.size > MAKS_MB * 1024 * 1024) return `Ukuran file maksimal ${MAKS_MB} MB.`;
  if (!/\.(pdf|jpe?g|png|webp|heic)$/i.test(f.name)) return "File harus PDF atau foto (JPG/PNG/WEBP/HEIC).";
  return null;
}

/**
 * Jendela unggah bukti. Tombol kirim aktif hanya bila file sudah dipilih.
 * onKirim(FormData) -> Promise; FormData berisi "bukti", "catatan" (bila ada), dan isian tambahan.
 */
export function BuktiDialog({
  judul, penjelasan, labelFile = "Scan / foto bukti", catatan, tombol = "Unggah & simpan",
  tambahan, isian = [], onKirim, onBatal,
}) {
  const [file, setFile] = useState(null);
  const [teks, setTeks] = useState("");
  // isian tambahan: [{ name, label, type: "datetime-local" | "select", options: {kode: label}, wajib, nilai }]
  const [nilai, setNilai] = useState(() => Object.fromEntries(isian.map((x) => [x.name, x.nilai ?? ""])));
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    const esc = (e) => e.key === "Escape" && !busy && onBatal();
    window.addEventListener("keydown", esc);
    ref.current?.focus();
    return () => window.removeEventListener("keydown", esc);
  }, [busy, onBatal]);

  async function kirim(e) {
    e.preventDefault();
    const salah = cekBerkas(file);
    if (salah) { setError(new Error(salah)); return; }
    if (catatan?.wajib && !teks.trim()) { setError(new Error(`${catatan.label} wajib diisi.`)); return; }
    const kosong = isian.find((x) => x.wajib && !nilai[x.name]);
    if (kosong) { setError(new Error(`${kosong.label} wajib diisi.`)); return; }
    const fd = new FormData();
    fd.append("bukti", file);
    for (const x of isian) {
      if (!nilai[x.name]) continue;
      fd.append(x.name, x.type === "datetime-local" ? new Date(nilai[x.name]).toISOString() : nilai[x.name]);
    }
    if (catatan) fd.append("catatan", teks);
    for (const [k, v] of Object.entries(tambahan || {})) if (v != null) fd.append(k, v);
    setBusy(true); setError(null);
    try { await onKirim(fd); } catch (err) { setError(err); setBusy(false); }
  }

  return (
    <div className="bukti-latar" onMouseDown={(e) => e.target === e.currentTarget && !busy && onBatal()}>
      <form className="bukti-dialog panel panel-pad" role="dialog" aria-modal="true" aria-labelledby="bukti-judul" onSubmit={kirim}>
        <h2 id="bukti-judul">{judul}</h2>
        <p className="small bukti-aturan">
          Status baru berubah setelah bukti diunggah. Tanpa file, status tetap seperti sekarang.
        </p>
        {penjelasan && <p className="small muted">{penjelasan}</p>}
        <ErrorBox error={error} />
        <Field label={`${labelFile} *`} hint={`PDF atau foto, maksimal ${MAKS_MB} MB. Di HP bisa langsung memotret.`}>
          <input ref={ref} type="file" accept={BUKTI_ACCEPT} onChange={(e) => { setFile(e.target.files[0] || null); setError(null); }} />
        </Field>
        {file && <div className="small bukti-terpilih">Dipilih: <b>{file.name}</b> ({(file.size / 1024 / 1024).toFixed(2)} MB)</div>}
        {isian.map((x) => (
          <Field key={x.name} label={`${x.label}${x.wajib ? " *" : ""}`} hint={x.hint}>
            {x.type === "select" ? (
              <select value={nilai[x.name]} onChange={(e) => setNilai({ ...nilai, [x.name]: e.target.value })}>
                <option value="">Pilih...</option>
                {Object.entries(x.options).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
              </select>
            ) : (
              <input type={x.type || "text"} value={nilai[x.name]} onChange={(e) => setNilai({ ...nilai, [x.name]: e.target.value })} />
            )}
          </Field>
        ))}
        {catatan && (
          <Field label={`${catatan.label}${catatan.wajib ? " *" : ""}`}>
            <textarea rows={3} value={teks} placeholder={catatan.placeholder} onChange={(e) => setTeks(e.target.value)} />
          </Field>
        )}
        <div className="form-actions">
          <button className="btn btn-primary" disabled={busy || !file}>{busy ? "Mengunggah..." : tombol}</button>
          <button type="button" className="btn" disabled={busy} onClick={onBatal}>Batal</button>
        </div>
      </form>
    </div>
  );
}

/** Tautan ke file bukti, atau keterangan "belum ada" untuk data lama yang ditutup sebelum aturan ini. */
export function LinkBukti({ url, label = "Lihat bukti", kosong = "Belum ada bukti" }) {
  if (url) return <a className="bukti-link" href={url} target="_blank" rel="noreferrer">{label}</a>;
  return <span className="small muted">{kosong}</span>;
}
