// Rapat P2K3 (Permenaker No. 13 Tahun 2025) dan daftar induk dokumen SMK3 (PP No. 50 Tahun 2012)
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../api";
import { useAuth } from "../../auth";
import ResourcePage, { nowLocal } from "../../components/Resource";
import { BUKTI_ACCEPT, LinkBukti } from "../../components/Bukti";
import { Badge } from "../../components/ui";
import { ELEMEN_SMK3, JENIS_DOK, STATUS_DOK_SMK3, UNSUR_P2K3, fmtDate, fmtDateTime } from "../../labels";

function semesterNow() {
  const d = new Date();
  return `${d.getFullYear()}-${d.getMonth() < 6 ? 1 : 2}`;
}

export function P2K3() {
  const { isHSE } = useAuth();
  const [msg, setMsg] = useState(null);
  const [anggota, setAnggota] = useState([]);
  useEffect(() => { api("/profil-perusahaan/").then((p) => setAnggota(p.anggota_p2k3 || [])).catch(() => {}); }, []);
  return (
    <>
      {msg && <div className="alert alert-ok">{msg}</div>}
      <ResourcePage
        title="Rapat P2K3"
        desc="Notulen rapat Panitia Pembina K3. Keputusan yang punya PIC dapat langsung dijadikan CAPA. Laporan pelaksanaan P2K3 disampaikan ke Disnaker provinsi setiap 6 bulan (Permenaker No. 13 Tahun 2025)."
        endpoint="/p2k3/" printDoc="notulen-p2k3" newLabel="Catat rapat"
        headExtra={<Link className="btn" to={`/cetak/laporan-p2k3/${semesterNow()}`} target="_blank">Laporan semester P2K3</Link>}
        defaults={() => ({
          tanggal: nowLocal(), keputusan: [],
          peserta: anggota.map((a) => ({ nama: a.nama, jabatan: a.jabatan, unsur: a.unsur })),
        })}
        columns={[
          { label: "Nomor", key: "nomor", className: "num" },
          { label: "Tanggal", render: (r) => fmtDateTime(r.tanggal) },
          { label: "Agenda", render: (r) => <span style={{ whiteSpace: "pre-line" }}>{r.agenda}</span> },
          { label: "Peserta", render: (r) => r.peserta.length },
          { label: "Keputusan", render: (r) => `${r.keputusan.length} (${r.keputusan.filter((k) => k.capa).length} jadi CAPA)` },
        ]}
        rowActions={(r, reload) => (isHSE && r.keputusan.some((k) => k.pic && !k.capa)
          ? <button className="btn btn-sm btn-ok" onClick={() => api(`/p2k3/${r.id}/buat-capa/`, { method: "POST" }).then((d) => { setMsg(`${d.dibuat} keputusan dijadikan CAPA.`); reload(); })}>Jadikan CAPA</button>
          : null)}
        fields={[
          { key: "tanggal", label: "Waktu rapat", type: "datetime", required: true },
          { key: "tempat", label: "Tempat", required: true },
          { key: "pimpinan_rapat", label: "Pimpinan rapat", required: true },
          { key: "notulis", label: "Notulis" },
          { key: "agenda", label: "Agenda", type: "textarea", required: true },
          { key: "pembahasan", label: "Pembahasan", type: "textarea", rows: 5 },
          {
            key: "peserta", label: "Peserta rapat", type: "rows", addLabel: "Tambah peserta",
            columns: [
              { key: "nama", label: "Nama", width: 200 },
              { key: "jabatan", label: "Jabatan", width: 200 },
              { key: "unsur", label: "Unsur", type: "select", options: UNSUR_P2K3, width: 160 },
            ],
          },
          {
            key: "keputusan", label: "Keputusan / tindak lanjut", type: "rows", addLabel: "Tambah keputusan",
            columns: [
              { key: "uraian", label: "Uraian keputusan", width: 300 },
              { key: "pic", label: "PIC", type: "user", width: 200 },
              { key: "tenggat", label: "Tenggat", type: "date", width: 150 },
            ],
          },
        ]}
      />
    </>
  );
}

function Kesiapan({ tick, reload }) {
  const { isHSE } = useAuth();
  const [rows, setRows] = useState([]);
  const [busy, setBusy] = useState(false);
  const [pesan, setPesan] = useState("");
  useEffect(() => { api("/dokumen-smk3/kesiapan/").then(setRows).catch(() => {}); }, [tick]);
  const total = rows.reduce((n, e) => n + e.jumlah, 0);
  const berlaku = rows.reduce((n, e) => n + e.berlaku + e.perlu_tinjau, 0);

  async function isiStandar() {
    if (!window.confirm("Tambahkan daftar dokumen standar SMK3 (12 elemen PP 50/2012)?\n\n"
      + "Dokumen yang kodenya sudah ada tidak diubah. Dokumen baru berstatus \"Belum ada file\" sampai file yang sudah disahkan diunggah.")) return;
    setBusy(true);
    try {
      const r = await api("/dokumen-smk3/isi-standar/", { method: "POST" });
      setPesan(`${r.dibuat} dokumen standar ditambahkan${r.dilewati ? `, ${r.dilewati} sudah ada` : ""}. Hapus yang tidak relevan, lalu unggah file tiap dokumen.`);
      reload();
    } catch (e) { setPesan(e.message); } finally { setBusy(false); }
  }

  return (
    <section className="panel" style={{ marginBottom: 16 }}>
      <div className="panel-head">
        <h2>Dokumen per elemen audit SMK3</h2>
        <span className="muted small">PP 50/2012, 12 elemen{total ? ` · ${berlaku} dari ${total} dokumen sudah ada file` : ""}</span>
        {isHSE && <button className="btn btn-sm" style={{ marginLeft: "auto" }} disabled={busy} onClick={isiStandar}>
          {busy ? "Mengisi..." : "Isi daftar dokumen standar"}</button>}
      </div>
      {pesan && <div className="alert alert-ok" style={{ margin: "0 16px 12px" }}>{pesan}</div>}
      <div className="elemen-grid">
        {rows.map((e) => (
          <div key={e.elemen} className={`elemen ${e.jumlah === 0 ? "kosong" : e.perlu_tinjau || e.belum_ada ? "warn" : ""}`}>
            <span className="elemen-no">{e.elemen}</span>
            <span className="elemen-nama">{e.nama}</span>
            <span className="elemen-n">
              {e.jumlah} dok.{e.belum_ada ? `, ${e.belum_ada} belum ada file` : ""}{e.perlu_tinjau ? `, ${e.perlu_tinjau} perlu ditinjau` : ""}
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}

// Perubahan status dokumen yang wajib disertai file dokumen baru (sama dengan aturan di server).
function fileDokumenWajib(f, d) {
  if (!d) return f.tanggal_berlaku ? "Dokumen dengan tanggal berlaku harus disertai file yang sudah disahkan." : null;
  const beda = (a, b) => (a || "") !== (b || "");
  if (!d.file && (beda(f.tanggal_berlaku, d.tanggal_berlaku) || beda(f.tanggal_tinjau, d.tanggal_tinjau)))
    return "Dokumen ini belum punya file. Unggah file yang sudah disahkan bersamaan dengan tanggal berlakunya.";
  if (d.dicabut && !f.dicabut) return "Memberlakukan kembali dokumen wajib disertai file dokumen baru.";
  if (Number(f.revisi || 0) > Number(d.revisi || 0)) return "Naik revisi wajib disertai file dokumen revisi.";
  if (!f.dicabut && (beda(f.tanggal_berlaku, d.tanggal_berlaku) || beda(f.tanggal_tinjau, d.tanggal_tinjau)))
    return "Perpanjangan / perubahan masa berlaku wajib disertai sertifikat / dokumen baru.";
  return null;
}

export function DokumenSmk3() {
  return (
    <ResourcePage
      title="Daftar induk dokumen SMK3"
      desc="Kebijakan, prosedur, instruksi kerja, izin, dan hasil riksa uji dengan nomor revisi dan tanggal tinjau. Setiap revisi atau perpanjangan tercatat di riwayat beserta file versi lamanya. Pengingat dikirim sebelum tanggal tinjau."
      endpoint="/dokumen-smk3/" printDoc="riwayat-dokumen" newLabel="Tambah dokumen" ordering="elemen" simpanSekaligus
      headExtra={<Link className="btn" to="/cetak/daftar-induk/berlaku" target="_blank">Cetak daftar induk</Link>}
      top={(reload, tick) => <Kesiapan tick={tick} reload={reload} />}
      filters={[{ key: "elemen", label: "Elemen", options: ELEMEN_SMK3 }, { key: "jenis", label: "Jenis", options: JENIS_DOK }]}
      defaults={() => ({ revisi: 0, jenis: "PROSEDUR", elemen: 6 })}
      columns={[
        { label: "Kode", key: "kode", className: "num" },
        { label: "Judul", render: (r) => <><b>{r.judul}</b><div className="muted small">{JENIS_DOK[r.jenis]}{r.dasar_hukum ? `, ${r.dasar_hukum}` : ""}</div></> },
        { label: "Elemen", render: (r) => <span className="small">{ELEMEN_SMK3[r.elemen]}</span> },
        { label: "Rev.", render: (r) => <>{r.revisi}<div className="muted small">{(r.riwayat || []).length} catatan</div></> },
        { label: "Tinjau", render: (r) => (r.tanggal_tinjau ? fmtDate(r.tanggal_tinjau) : "-") },
        { label: "Status", render: (r) => <>
          <Badge value={r.status} label={STATUS_DOK_SMK3[r.status]} />
          {r.dicabut && <div className="small"><LinkBukti url={r.bukti_cabut} label="Bukti cabut" kosong="Tanpa bukti (data lama)" /></div>}
        </> },
        { label: "File", render: (r) => (r.file ? <a href={r.file} target="_blank" rel="noreferrer">Buka</a> : "-") },
      ]}
      fields={[
        { key: "kode", label: "Kode dokumen", required: true, placeholder: "SOP-PTW-01" },
        { key: "judul", label: "Judul", required: true },
        { key: "jenis", label: "Jenis", type: "select", options: JENIS_DOK, required: true },
        { key: "elemen", label: "Elemen SMK3", type: "select", options: ELEMEN_SMK3, required: true },
        { key: "revisi", label: "Revisi", type: "number", min: 0 },
        { key: "tanggal_berlaku", label: "Tanggal berlaku", type: "date", hint: "Isi bersamaan dengan mengunggah file yang sudah disahkan. Kosongkan bila dokumen masih disiapkan." },
        { key: "tanggal_tinjau", label: "Tinjau / perpanjang paling lambat", type: "date" },
        { key: "pemilik", label: "Pemilik / bagian" },
        { key: "distribusi", label: "Distribusi / lokasi salinan", placeholder: "Asli: HSE; salinan: Produksi, Gudang" },
        { key: "dasar_hukum", label: "Dasar hukum" },
        { key: "dicabut", label: "Sudah tidak berlaku", type: "bool" },
        { key: "bukti_cabut", label: "Bukti pencabutan (memo / berita acara)", type: "file", accept: BUKTI_ACCEPT,
          showIf: (f) => f.dicabut,
          wajibJika: (f, d) => (d && f.dicabut && !d.dicabut ? "Dokumen baru berstatus tidak berlaku setelah bukti pencabutan diunggah." : null) },
        { key: "catatan", label: "Catatan", type: "textarea", rows: 2 },
        { key: "file", label: "File dokumen", type: "file", accept: BUKTI_ACCEPT, wajibJika: fileDokumenWajib },
        { type: "note", label: "Saat merevisi, memperpanjang, mencabut, atau memberlakukan kembali: file / scan pendukung WAJIB diunggah bersamaan, kalau tidak, perubahan ditolak dan status dokumen tetap. File versi lama tetap tersimpan di riwayat (tombol Cetak pada baris dokumen)." },
        { key: "ringkasan_perubahan", label: "Ringkasan perubahan / alasan", type: "textarea", rows: 2, placeholder: "mis. Perpanjangan riksa uji forklift 2026 oleh PJK3 PT ABC; atau: revisi langkah 4 karena mesin baru" },
      ]}
    />
  );
}
