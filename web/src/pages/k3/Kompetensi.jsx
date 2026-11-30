// Pelatihan / safety induction, toolbox meeting, dan sertifikat kompetensi (SIO, AK3, P3K)
import { api } from "../../api";
import { useAuth } from "../../auth";
import ResourcePage, { nowLocal, today } from "../../components/Resource";
import { Badge } from "../../components/ui";
import { JENIS_PELATIHAN, STATUS_SERTIFIKAT, fmtDate, fmtDateTime, fmtNum } from "../../labels";

export function Pelatihan() {
  return (
    <ResourcePage
      title="Pelatihan & safety induction"
      desc="Catat setiap pelatihan, induction tamu/kontraktor, dan nilai pre/post test. Jam-orang pelatihan masuk laporan P2K3."
      endpoint="/pelatihan/" printDoc="pelatihan" newLabel="Catat pelatihan"
      filters={[{ key: "jenis", label: "Jenis", options: JENIS_PELATIHAN }]}
      defaults={() => ({ jenis: "SAFETY_INDUCTION", tanggal: today(), durasi_jam: 1, nilai_lulus: 70, peserta: [] })}
      columns={[
        { label: "Nomor", key: "nomor", className: "num" },
        { label: "Pelatihan", render: (r) => <><b>{r.judul}</b><div className="muted small">{JENIS_PELATIHAN[r.jenis]}{r.instruktur ? `, ${r.instruktur}` : ""}</div></> },
        { label: "Tanggal", render: (r) => fmtDate(r.tanggal) },
        { label: "Peserta", key: "jumlah_peserta" },
        { label: "Jam-orang", render: (r) => fmtNum(r.jam_orang, 1) },
      ]}
      fields={[
        { key: "jenis", label: "Jenis", type: "select", options: JENIS_PELATIHAN, required: true },
        { key: "judul", label: "Judul / materi utama", required: true },
        { key: "tanggal", label: "Tanggal", type: "date", required: true },
        { key: "durasi_jam", label: "Durasi (jam)", type: "number", min: 0 },
        { key: "instruktur", label: "Instruktur" },
        { key: "lembaga", label: "Lembaga / PJK3" },
        { key: "lokasi", label: "Lokasi" },
        { key: "nilai_lulus", label: "Nilai minimal lulus", type: "number", min: 0, max: 100 },
        { key: "materi", label: "Pokok materi", type: "textarea" },
        {
          key: "peserta", label: "Peserta", type: "rows", addLabel: "Tambah peserta",
          columns: [
            { key: "user", label: "Karyawan", type: "user", width: 200 },
            { key: "nama", label: "atau nama tamu / kontraktor", width: 180 },
            { key: "perusahaan", label: "Perusahaan", width: 140 },
            { key: "hadir", label: "Hadir", type: "bool", width: 60, default: true },
            { key: "nilai_pre", label: "Pre test", type: "number", width: 80 },
            { key: "nilai_post", label: "Post test", type: "number", width: 80 },
          ],
        },
      ]}
    />
  );
}

function HadirButton({ row, reload }) {
  if (row.saya_hadir) return <span className="badge badge-ok">Saya hadir</span>;
  if (Date.now() - new Date(row.waktu).getTime() > 864e5) return null;
  return <button className="btn btn-sm btn-ok" onClick={() => api(`/toolbox/${row.id}/hadir/`, { method: "POST" }).then(reload)}>Saya hadir</button>;
}

export function Toolbox() {
  const { user } = useAuth();
  return (
    <ResourcePage
      title="Toolbox meeting"
      desc="Safety talk 5-15 menit sebelum mulai kerja. Pekerja dapat mengonfirmasi kehadiran sendiri dari HP dalam 24 jam."
      endpoint="/toolbox/" printDoc="toolbox" newLabel="Catat toolbox meeting"
      defaults={() => ({ waktu: nowLocal(), durasi_menit: 10, pemimpin: user.id, peserta: [] })}
      columns={[
        { label: "Nomor", key: "nomor", className: "num" },
        { label: "Topik", render: (r) => <><b>{r.topik}</b><div className="muted small">{r.lokasi}</div></> },
        { label: "Waktu", render: (r) => fmtDateTime(r.waktu) },
        { label: "Pemimpin", key: "pemimpin_nama" },
        { label: "Hadir", key: "jumlah_peserta" },
      ]}
      rowActions={(r, reload) => <HadirButton row={r} reload={reload} />}
      fields={[
        { key: "topik", label: "Topik", required: true },
        { key: "lokasi", label: "Lokasi", required: true },
        { key: "waktu", label: "Waktu", type: "datetime", required: true },
        { key: "durasi_menit", label: "Durasi (menit)", type: "number", min: 1 },
        { key: "pemimpin", label: "Dipimpin oleh", type: "user", required: true },
        { key: "materi", label: "Ringkasan materi / pesan keselamatan", type: "textarea" },
        { key: "bahaya_hari_ini", label: "Bahaya pekerjaan hari ini", type: "textarea", rows: 2 },
        { key: "foto", label: "Foto kegiatan", type: "file", accept: "image/*" },
        {
          key: "peserta", label: "Daftar hadir", type: "rows", addLabel: "Tambah peserta",
          columns: [
            { key: "user", label: "Karyawan", type: "user", width: 220 },
            { key: "nama", label: "atau nama tamu / kontraktor", width: 200 },
            { key: "perusahaan", label: "Perusahaan", width: 160 },
          ],
        },
      ]}
    />
  );
}

export function Sertifikat() {
  return (
    <ResourcePage
      title="Sertifikat kompetensi"
      desc="SIO operator, Ahli K3, petugas P3K, juru las, dan lisensi lain. Pengingat otomatis dikirim H-60, H-30, H-7, dan H-0."
      endpoint="/sertifikasi/" newLabel="Tambah sertifikat" ordering="berlaku_sampai"
      filters={[{ key: "jatuh_tempo", label: "Masa berlaku", options: { 1: "Habis / ≤ 60 hari" } }]}
      columns={[
        { label: "Sertifikat", render: (r) => <><b>{r.nama}</b><div className="muted small">{r.nomor || "-"}{r.penerbit ? `, ${r.penerbit}` : ""}</div></> },
        { label: "Pemilik", key: "user_nama" },
        { label: "Berlaku sampai", render: (r) => fmtDate(r.berlaku_sampai) },
        { label: "Status", render: (r) => <Badge value={r.status} label={STATUS_SERTIFIKAT[r.status]} /> },
        { label: "File", render: (r) => (r.file ? <a href={r.file} target="_blank" rel="noreferrer">Buka</a> : "-") },
      ]}
      fields={[
        { key: "user", label: "Pemilik", type: "user", required: true },
        { key: "nama", label: "Nama sertifikat", required: true, placeholder: "SIO Operator Forklift" },
        { key: "nomor", label: "Nomor" },
        { key: "penerbit", label: "Penerbit", placeholder: "Kemnaker RI / Disnaker" },
        { key: "berlaku_sampai", label: "Berlaku sampai", type: "date", hint: "Kosongkan bila tanpa masa berlaku" },
        { key: "file", label: "Scan sertifikat", type: "file", accept: "image/*,application/pdf" },
      ]}
    />
  );
}
