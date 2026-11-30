// Kesehatan kerja: pemeriksaan kesehatan (MCU) dan pengukuran lingkungan kerja
import { useState } from "react";
import { useAuth } from "../../auth";
import ResourcePage, { Tabs, addDays, today } from "../../components/Resource";
import { Badge } from "../../components/ui";
import { ARAH_NAB, FAKTOR_LK, JENIS_MCU, KELAIKAN, STATUS_JADWAL, fmtDate, fmtNum } from "../../labels";

export default function Kesehatan() {
  const { user } = useAuth();
  const medis = ["HSE_OFFICER", "ADMIN"].includes(user.role);
  const [tab, setTab] = useState(medis || user.role === "PEKERJA" ? "mcu" : "lk");
  const tabs = [...(medis || user.role === "PEKERJA" ? [["mcu", "Pemeriksaan kesehatan (MCU)"]] : []), ["lk", "Pengukuran lingkungan kerja"]];
  return (
    <>
      <Tabs tabs={tabs} value={tab} onChange={setTab} />
      {tab === "mcu" ? <Mcu canWrite={medis} /> : <LingkunganKerja />}
    </>
  );
}

function Mcu({ canWrite }) {
  return (
    <ResourcePage
      title="Pemeriksaan kesehatan tenaga kerja"
      desc="Sebelum bekerja, berkala, dan khusus (Permenakertrans PER.02/MEN/1980). Hanya kesimpulan kelaikan yang dicatat; hasil medis lengkap diunggah sebagai lampiran rahasia. Hanya HSE Officer, Admin, dan pekerja yang bersangkutan yang dapat melihatnya."
      endpoint="/mcu/" printDoc="mcu" newLabel="Catat MCU" canWrite={canWrite}
      filters={[{ key: "kelaikan", label: "Kelaikan", options: KELAIKAN }, { key: "jenis", label: "Jenis", options: JENIS_MCU }]}
      defaults={() => ({ jenis: "BERKALA", tanggal: today(), kelaikan: "FIT", berlaku_sampai: addDays(365) })}
      columns={[
        { label: "Pekerja", render: (r) => <><b>{r.pekerja_nama}</b><div className="muted small">{r.departemen}</div></> },
        { label: "Jenis", render: (r) => JENIS_MCU[r.jenis] },
        { label: "Tanggal", render: (r) => fmtDate(r.tanggal) },
        { label: "Kelaikan", render: (r) => <><Badge value={r.kelaikan} label={KELAIKAN[r.kelaikan]} />{r.rekomendasi && <div className="small muted">{r.rekomendasi}</div>}</> },
        { label: "MCU berikutnya", render: (r) => <>{fmtDate(r.berlaku_sampai)} <Badge value={r.status_jadwal} label={STATUS_JADWAL[r.status_jadwal]} /></> },
        { label: "Hasil", render: (r) => (r.lampiran ? <a href={r.lampiran} target="_blank" rel="noreferrer">Buka</a> : "-") },
      ]}
      fields={[
        { key: "pekerja", label: "Pekerja", type: "user", required: true },
        { key: "jenis", label: "Jenis pemeriksaan", type: "select", options: JENIS_MCU, required: true },
        { key: "tanggal", label: "Tanggal pemeriksaan", type: "date", required: true },
        { key: "pemeriksa", label: "Klinik / dokter pemeriksa" },
        { key: "kelaikan", label: "Kesimpulan kelaikan kerja", type: "select", options: KELAIKAN, required: true },
        { key: "berlaku_sampai", label: "Pemeriksaan berikutnya", type: "date" },
        { key: "rekomendasi", label: "Rekomendasi / pembatasan kerja", type: "textarea", rows: 2, hint: "Contoh: tidak bekerja di ketinggian. Jangan tulis diagnosis." },
        { key: "lampiran", label: "Hasil MCU lengkap (rahasia)", type: "file", accept: "application/pdf,image/*" },
      ]}
    />
  );
}

function LingkunganKerja() {
  return (
    <ResourcePage
      title="Pengukuran lingkungan kerja"
      desc="Hasil ukur faktor fisika, kimia, biologi, ergonomi, psikologi, dan pencahayaan dibandingkan nilai ambang batas (Permenaker No. 5 Tahun 2018)."
      endpoint="/lingkungan-kerja/" printDoc="lingkungan-kerja" newLabel="Catat pengukuran"
      filters={[{ key: "faktor", label: "Faktor", options: FAKTOR_LK }]}
      defaults={() => ({ tanggal: today(), faktor: "FISIKA", arah: "MAKS" })}
      columns={[
        { label: "Nomor", key: "nomor", className: "num" },
        { label: "Parameter", render: (r) => <><b>{r.parameter}</b><div className="muted small">{r.lokasi}, {FAKTOR_LK[r.faktor]}</div></> },
        { label: "Tanggal", render: (r) => fmtDate(r.tanggal) },
        { label: "Hasil", render: (r) => `${fmtNum(r.nilai, 1)} ${r.satuan}` },
        { label: "NAB / standar", render: (r) => `${r.arah === "MIN" ? "≥" : "≤"} ${fmtNum(r.nab, 1)} ${r.satuan}` },
        { label: "Status", render: (r) => (r.memenuhi ? <span className="badge badge-ok">Memenuhi</span> : <span className="badge badge-danger">Tidak memenuhi</span>) },
      ]}
      fields={[
        { key: "tanggal", label: "Tanggal", type: "date", required: true },
        { key: "lokasi", label: "Lokasi / titik ukur", required: true },
        { key: "faktor", label: "Faktor", type: "select", options: FAKTOR_LK, required: true },
        { key: "parameter", label: "Parameter", required: true, placeholder: "Kebisingan 8 jam/hari" },
        { key: "nilai", label: "Hasil ukur", type: "number", required: true },
        { key: "satuan", label: "Satuan", required: true, placeholder: "dBA, lux, mg/m3, ppm" },
        { key: "nab", label: "NAB / standar", type: "number", required: true, hint: "Lihat lampiran Permenaker 5/2018" },
        { key: "arah", label: "Jenis batas", type: "select", options: ARAH_NAB, required: true },
        { key: "pelaksana", label: "Pelaksana pengukuran", placeholder: "Internal / PJK3 / laboratorium" },
        { key: "no_laporan", label: "No. laporan hasil uji" },
        { key: "tindak_lanjut", label: "Tindak lanjut bila tidak memenuhi", type: "textarea", rows: 2 },
        { key: "lampiran", label: "Laporan hasil uji", type: "file", accept: "application/pdf,image/*" },
      ]}
    />
  );
}
