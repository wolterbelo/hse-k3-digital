// Kerangka dokumen cetak: kop perusahaan, kotak identitas dokumen, tabel isian, kolom tanda tangan.
// Semua dokumen di cetak/docs.jsx memakai komponen di sini agar tampilannya seragam.

export const tgl = (s) => (s ? new Date(s).toLocaleDateString("id-ID", { day: "numeric", month: "long", year: "numeric" }) : "");
export const jam = (s) => (s ? new Date(s).toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" }) : "");
export const angka = (n, d = 0) => (n == null || n === "" ? "" : Number(n).toLocaleString("id-ID", { maximumFractionDigits: d, minimumFractionDigits: d }));

function inisial(nama = "") {
  return nama.replace(/^(PT|CV|UD)\.?\s*/i, "").split(/\s+/).filter(Boolean).slice(0, 3).map((w) => w[0]).join("").toUpperCase();
}

export function Kop({ prof, meta, nomor, tanggal }) {
  return (
    <table className="doc-kop">
      <tbody>
        <tr>
          <td rowSpan={4} className="doc-logo">
            {prof?.logo_url ? <img src={prof.logo_url} alt={prof?.nama || "Logo"} /> : <div>{inisial(prof?.nama)}</div>}
          </td>
          <td rowSpan={4} className="doc-perusahaan">
            <b>{prof?.nama || "NAMA PERUSAHAAN"}</b>
            <span>{prof?.alamat}</span>
            {(prof?.telepon || prof?.email) && <span>{[prof.telepon, prof.email].filter(Boolean).join(" | ")}</span>}
          </td>
          <td className="doc-meta-k">No. formulir</td><td className="doc-meta-v">{meta.kode}</td>
        </tr>
        <tr><td className="doc-meta-k">No. dokumen</td><td className="doc-meta-v">{nomor || ""}</td></tr>
        <tr><td className="doc-meta-k">Revisi</td><td className="doc-meta-v">{meta.revisi ?? "00"}</td></tr>
        <tr><td className="doc-meta-k">Tanggal</td><td className="doc-meta-v">{tanggal ? tgl(tanggal) : ""}</td></tr>
        <tr><td colSpan={4} className="doc-judul">{meta.judul}</td></tr>
      </tbody>
    </table>
  );
}

// Tabel label : isian. rows = [[label, nilai], ...]; cols = 2 untuk dua pasang per baris
export function KV({ rows, cols = 1, labelWidth = "28%" }) {
  const chunk = [];
  for (let i = 0; i < rows.length; i += cols) chunk.push(rows.slice(i, i + cols));
  const lw = cols === 1 ? labelWidth : `${Math.round(40 / cols)}%`;
  return (
    <table className="doc-kv">
      <tbody>
        {chunk.map((c, i) => (
          <tr key={i}>
            {c.map(([k, v], j) => [
              <td key={`k${j}`} className="doc-kv-k" style={{ width: lw }}>{k}</td>,
              <td key={`v${j}`} className="doc-kv-v">{v === 0 ? "0" : v || ""}</td>,
            ])}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function Seksi({ no, judul, children }) {
  return (
    <section className="doc-seksi">
      <h3>{no ? `${no}. ` : ""}{judul}</h3>
      {children}
    </section>
  );
}

export function Kotak({ on, children }) {
  return <span className="doc-kotak"><i>{on ? "✓" : ""}</i>{children}</span>;
}

// Tabel berulang. rows boleh kosong -> diisi baris kosong sebanyak `kosong`
export function Tabel({ kolom, rows = [], kosong = 0, render, nomor = true, kecil }) {
  const sisa = Math.max(0, kosong - rows.length);
  return (
    <table className={`doc-tbl ${kecil ? "kecil" : ""}`}>
      <thead>
        <tr>
          {nomor && <th style={{ width: 28 }}>No</th>}
          {kolom.map((k) => <th key={k.label} style={{ width: k.w }}>{k.label}</th>)}
        </tr>
      </thead>
      <tbody>
        {rows.map((r, i) => (
          <tr key={i}>
            {nomor && <td className="c">{i + 1}</td>}
            {render(r, i).map((c, j) => <td key={j} className={kolom[j]?.c ? "c" : ""}>{c}</td>)}
          </tr>
        ))}
        {Array.from({ length: sisa }).map((_, i) => (
          <tr key={`k${i}`} className="doc-kosong">
            {nomor && <td className="c">{rows.length + i + 1}</td>}
            {kolom.map((k) => <td key={k.label}>&nbsp;</td>)}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function Garis({ n = 3 }) {
  return <div className="doc-garis">{Array.from({ length: n }).map((_, i) => <div key={i} />)}</div>;
}

export function Teks({ children, n = 3 }) {
  return children ? <div className="doc-teks">{children}</div> : <Garis n={n} />;
}

// items = [{ peran: "Dibuat oleh", nama, jabatan, tanggal }]
export function Ttd({ items, kota }) {
  return (
    <div className="doc-ttd" style={{ gridTemplateColumns: `repeat(${items.length}, 1fr)` }}>
      {items.map((t, i) => (
        <div key={i}>
          <div>{t.tanggal !== undefined ? `${kota ? `${kota}, ` : ""}${t.tanggal || "...................."}` : <>&nbsp;</>}</div>
          <div>{t.peran}</div>
          <div className="doc-ttd-ruang" />
          <div className="doc-ttd-nama">{t.nama || "(..............................)"}</div>
          <div>{t.jabatan}</div>
        </div>
      ))}
    </div>
  );
}

export function Catatan({ children }) {
  return <p className="doc-catatan">{children}</p>;
}
