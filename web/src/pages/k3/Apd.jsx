// Serah terima Alat Pelindung Diri (Permenakertrans PER.08/MEN/VII/2010)
import { api } from "../../api";
import { useAuth } from "../../auth";
import ResourcePage, { today } from "../../components/Resource";
import { Badge } from "../../components/ui";
import { ALASAN_APD, KATEGORI_APD, STATUS_GANTI, fmtDate, fmtDateTime } from "../../labels";

export default function Apd() {
  const { user } = useAuth();
  return (
    <ResourcePage
      title="Serah terima APD"
      desc="APD wajib disediakan cuma-cuma dan sesuai SNI. Pekerja mengonfirmasi penerimaan dari HP atau web sebagai tanda terima digital."
      endpoint="/apd/" printDoc="apd" newLabel="Serahkan APD"
      filters={[{ key: "kategori", label: "Kategori", options: KATEGORI_APD }, { key: "alasan", label: "Alasan", options: ALASAN_APD }]}
      defaults={() => ({ tanggal_serah: today(), jumlah: 1, alasan: "BARU" })}
      columns={[
        { label: "Nomor", key: "nomor", className: "num" },
        { label: "Penerima", render: (r) => <><b>{r.penerima_nama}</b><div className="muted small">{r.departemen}</div></> },
        { label: "APD", render: (r) => <><b>{r.jumlah} x {r.nama_item}</b><div className="muted small">{KATEGORI_APD[r.kategori]}{r.ukuran ? `, ukuran ${r.ukuran}` : ""}</div></> },
        { label: "Diserahkan", render: (r) => fmtDate(r.tanggal_serah) },
        { label: "Ganti berikutnya", render: (r) => <>{fmtDate(r.ganti_berikut)} <Badge value={r.status_ganti} label={STATUS_GANTI[r.status_ganti]} /></> },
        { label: "Tanda terima", render: (r) => (r.diterima_pada ? <span className="small">Diterima {fmtDateTime(r.diterima_pada)}</span> : <span className="badge badge-warn">Belum dikonfirmasi</span>) },
      ]}
      rowActions={(r, reload) => (!r.diterima_pada && r.penerima === user.id
        ? <button className="btn btn-sm btn-ok" onClick={() => api(`/apd/${r.id}/terima/`, { method: "POST" }).then(reload)}>Saya terima</button>
        : null)}
      fields={[
        { key: "penerima", label: "Penerima", type: "user", required: true },
        { key: "kategori", label: "Kategori APD", type: "select", options: KATEGORI_APD, required: true },
        { key: "nama_item", label: "Nama APD", required: true, placeholder: "Safety shoes / earplug / full body harness" },
        { key: "merek_tipe", label: "Merek / tipe / SNI" },
        { key: "ukuran", label: "Ukuran" },
        { key: "jumlah", label: "Jumlah", type: "number", min: 1 },
        { key: "tanggal_serah", label: "Tanggal serah", type: "date", required: true },
        { key: "umur_pakai_bulan", label: "Umur pakai (bulan)", type: "number", min: 1, hint: "Untuk pengingat penggantian" },
        { key: "alasan", label: "Alasan", type: "select", options: ALASAN_APD, required: true },
        { key: "catatan", label: "Catatan", type: "textarea", rows: 2 },
      ]}
    />
  );
}
