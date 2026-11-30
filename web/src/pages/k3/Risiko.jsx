// HIRADC (identifikasi bahaya, penilaian & pengendalian risiko) dan JSA (analisis keselamatan pekerjaan)
import { useState } from "react";
import { api } from "../../api";
import { useAuth } from "../../auth";
import ResourcePage, { today, addDays } from "../../components/Resource";
import { BuktiDialog, LinkBukti } from "../../components/Bukti";
import { Badge } from "../../components/ui";
import {
  HIERARKI, KONDISI, STATUS_DOK, TINGKAT_RISIKO, TONE_RISIKO, fmtDate, tingkatRisiko,
} from "../../labels";

// pilihan pendek 1-5 untuk kolom tabel (keterangan lengkap ada di catatan formulir)
const SKALA = { 1: "1", 2: "2", 3: "3", 4: "4", 5: "5" };

function RiskBadge({ p, k }) {
  const [skor, t] = tingkatRisiko(p, k);
  if (!skor) return <span className="muted">-</span>;
  return <Badge value={t} tone={TONE_RISIKO[t]} label={`${skor} ${TINGKAT_RISIKO[t]}`} />;
}

// Menyetujui = mengunggah scan lembar yang sudah ditandatangani. Tanpa scan, status tetap Draft.
function Approve({ row, reload, endpoint, cetak }) {
  const { user } = useAuth();
  const [buka, setBuka] = useState(false);
  if (row.status !== "DRAFT" || !["HSE_OFFICER", "ADMIN"].includes(user.role)) return null;
  return (
    <>
      <button className="btn btn-sm btn-ok" onClick={() => setBuka(true)}>Setujui</button>
      {buka && (
        <BuktiDialog
          judul={`Setujui ${row.nomor}`}
          penjelasan={<>Cetak dokumen ini (<a href={`/cetak/${cetak}/${row.id}`} target="_blank" rel="noreferrer">buka cetakan</a>),
            tandatangani bagian persetujuan, lalu unggah scan / fotonya di sini.</>}
          labelFile="Scan lembar bertanda tangan"
          tombol="Unggah & setujui"
          onBatal={() => setBuka(false)}
          onKirim={async (fd) => { await api(`${endpoint}${row.id}/setujui/`, { method: "POST", body: fd }); setBuka(false); reload(); }}
        />
      )}
    </>
  );
}

function StatusDok({ r }) {
  return (
    <>
      <Badge value={r.status} label={STATUS_DOK[r.status]} />
      {r.status === "DISETUJUI" && <div className="small"><LinkBukti url={r.bukti_persetujuan} label="Scan bertanda tangan" kosong="Tanpa scan (data lama)" /></div>}
    </>
  );
}

export function Hiradc() {
  return (
    <ResourcePage
      title="HIRADC / IBPR"
      desc="Identifikasi bahaya, penilaian risiko (peluang x keparahan, matriks 5x5), dan pengendalian berdasarkan hierarki."
      endpoint="/hiradc/" printDoc="hiradc" newLabel="Buat HIRADC"
      filters={[{ key: "status", label: "Status", options: STATUS_DOK }]}
      defaults={() => ({ tanggal: today(), tanggal_tinjau: addDays(365), items: [] })}
      columns={[
        { label: "Nomor", key: "nomor", className: "num" },
        { label: "Judul", render: (r) => <><b>{r.judul}</b><div className="muted small">{[r.departemen, r.area].filter(Boolean).join(", ")}</div></> },
        { label: "Tanggal", render: (r) => fmtDate(r.tanggal) },
        { label: "Risiko", render: (r) => (
          <div className="risk-sum">
            {Object.entries(r.ringkasan).filter(([, n]) => n).map(([k, n]) => <Badge key={k} value={k} tone={TONE_RISIKO[k]} label={`${n} ${TINGKAT_RISIKO[k]}`} />)}
          </div>
        ) },
        { label: "Rev.", key: "revisi" },
        { label: "Status", render: (r) => <StatusDok r={r} /> },
      ]}
      rowActions={(r, reload) => <Approve row={r} reload={reload} endpoint="/hiradc/" cetak="hiradc" />}
      fields={[
        { key: "judul", label: "Judul", required: true, placeholder: "HIRADC Area Produksi CNC" },
        { key: "departemen", label: "Departemen" },
        { key: "area", label: "Area / lokasi" },
        { key: "tanggal", label: "Tanggal penyusunan", type: "date", required: true },
        { key: "tanggal_tinjau", label: "Tinjau ulang berikutnya", type: "date" },
        { key: "revisi", label: "Revisi ke", type: "number", min: 0 },
        { type: "note", label: "Peluang (P): 1 hampir tidak mungkin, 2 jarang, 3 mungkin, 4 sering, 5 hampir pasti. Keparahan (K): 1 tidak signifikan, 2 ringan (P3K), 3 sedang (medis), 4 berat (hilang hari kerja), 5 fatal. Skor = peluang x keparahan: 1-4 Rendah, 5-9 Sedang, 10-16 Tinggi, 20-25 Ekstrem. Risiko sisa = setelah rekomendasi pengendalian dijalankan. Mengubah HIRADC yang sudah disetujui akan mengembalikannya ke status Draft." },
        {
          key: "items", label: "Daftar bahaya & risiko", type: "rows", addLabel: "Tambah bahaya",
          columns: [
            { key: "kegiatan", label: "Kegiatan", width: 160, type: "textarea" },
            { key: "kondisi", label: "Kondisi", type: "select", options: KONDISI, width: 100 },
            { key: "bahaya", label: "Bahaya", width: 160, type: "textarea" },
            { key: "risiko", label: "Risiko / dampak", width: 160, type: "textarea" },
            { key: "peluang", label: "P", type: "select", options: SKALA, width: 62 },
            { key: "keparahan", label: "K", type: "select", options: SKALA, width: 62 },
            { key: "pengendalian", label: "Pengendalian yang ada", width: 180, type: "textarea" },
            { key: "rekomendasi", label: "Rekomendasi tambahan", width: 180, type: "textarea" },
            { key: "hierarki", label: "Hierarki", type: "select", options: HIERARKI, width: 120 },
            { key: "peluang_sisa", label: "P sisa", type: "select", options: SKALA, width: 62 },
            { key: "keparahan_sisa", label: "K sisa", type: "select", options: SKALA, width: 62 },
            { key: "pic", label: "PIC", width: 120 },
            { key: "regulasi", label: "Peraturan terkait", width: 140 },
          ],
          extra: { label: "Risiko awal / sisa", render: (r) => <div style={{ display: "grid", gap: 4 }}><RiskBadge p={r.peluang} k={r.keparahan} /><RiskBadge p={r.peluang_sisa} k={r.keparahan_sisa} /></div> },
        },
      ]}
    />
  );
}

export function Jsa() {
  return (
    <ResourcePage
      title="Job Safety Analysis (JSA)"
      desc="Uraikan pekerjaan per langkah, bahaya di tiap langkah, dan cara mengendalikannya. Lampirkan pada PTW. Semua pengguna boleh membuat JSA; HSE Officer memeriksa dan menyetujui."
      endpoint="/jsa/" printDoc="jsa" newLabel="Buat JSA"
      canWrite={true} canEditRow={(r) => !!r.bisa_ubah}
      filters={[{ key: "status", label: "Status", options: STATUS_DOK }]}
      defaults={() => ({ tanggal: today(), apd: ["Helm", "Sepatu safety"], langkah: [{ langkah: "", bahaya: "", pengendalian: "", pic: "" }] })}
      columns={[
        { label: "Nomor", key: "nomor", className: "num" },
        { label: "Pekerjaan", render: (r) => <><b>{r.pekerjaan}</b><div className="muted small">{r.lokasi}</div></> },
        { label: "Tanggal", render: (r) => fmtDate(r.tanggal) },
        { label: "Langkah", render: (r) => r.langkah.length },
        { label: "PTW", render: (r) => r.ptw_nomor || "-" },
        { label: "Dibuat oleh", render: (r) => r.dibuat_oleh_nama || "-" },
        { label: "Status", render: (r) => <StatusDok r={r} /> },
      ]}
      rowActions={(r, reload) => <Approve row={r} reload={reload} endpoint="/jsa/" cetak="jsa" />}
      fields={[
        { key: "pekerjaan", label: "Nama pekerjaan", required: true },
        { key: "lokasi", label: "Lokasi" },
        { key: "departemen", label: "Departemen" },
        { key: "tanggal", label: "Tanggal", type: "date", required: true },
        { key: "apd", label: "APD wajib", type: "tags", hint: "Pisahkan dengan koma", full: true },
        { key: "peralatan", label: "Peralatan yang digunakan", type: "textarea", rows: 2 },
        {
          key: "langkah", label: "Langkah pekerjaan", type: "rows", addLabel: "Tambah langkah",
          columns: [
            { key: "langkah", label: "Urutan langkah", width: 220, type: "textarea" },
            { key: "bahaya", label: "Potensi bahaya", width: 220, type: "textarea" },
            { key: "pengendalian", label: "Pengendalian", width: 240, type: "textarea" },
            { key: "pic", label: "Pelaksana", width: 120 },
          ],
        },
      ]}
    />
  );
}
