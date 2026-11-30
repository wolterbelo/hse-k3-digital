// Simulasi / latihan tanggap darurat
import { Link } from "react-router-dom";
import { useAuth } from "../../auth";
import ResourcePage, { today } from "../../components/Resource";
import { Badge } from "../../components/ui";
import { HASIL_DRILL, JENIS_DRILL, fmtDate } from "../../labels";

export default function Drill() {
  const { user, isHSE } = useAuth();
  return (
    <ResourcePage
      title="Simulasi tanggap darurat"
      desc="Catat setiap latihan evakuasi, pemadaman, tumpahan B3, dan P3K beserta waktu evakuasi dan temuan perbaikannya."
      endpoint="/drill/" printDoc="drill" newLabel="Catat simulasi"
      filters={[{ key: "jenis", label: "Jenis", options: JENIS_DRILL }]}
      defaults={() => ({ jenis: "KEBAKARAN", tanggal: today(), target_menit: 5, hasil: "BAIK", koordinator: user.id })}
      columns={[
        { label: "Nomor", key: "nomor", className: "num" },
        { label: "Simulasi", render: (r) => <><b>{JENIS_DRILL[r.jenis]}</b><div className="muted small">{r.lokasi}</div></> },
        { label: "Tanggal", render: (r) => fmtDate(r.tanggal) },
        { label: "Peserta", key: "jumlah_peserta" },
        { label: "Waktu evakuasi", render: (r) => r.durasi_evakuasi_menit == null ? "-" : (
          <span style={{ color: r.durasi_evakuasi_menit > r.target_menit ? "var(--merah)" : undefined, fontWeight: 600 }}>
            {r.durasi_evakuasi_menit} mnt <span className="muted small">(target {r.target_menit})</span>
          </span>) },
        { label: "Hasil", render: (r) => <Badge value={r.hasil} label={HASIL_DRILL[r.hasil]} /> },
      ]}
      rowActions={(r) => (isHSE && r.temuan
        ? <Link className="btn btn-sm" to={`/capa?baru=1`}>Buat CAPA</Link> : null)}
      fields={[
        { key: "jenis", label: "Jenis simulasi", type: "select", options: JENIS_DRILL, required: true },
        { key: "tanggal", label: "Tanggal", type: "date", required: true },
        { key: "lokasi", label: "Lokasi", required: true },
        { key: "koordinator", label: "Koordinator", type: "user" },
        { key: "skenario", label: "Skenario", type: "textarea", required: true },
        { key: "jumlah_peserta", label: "Jumlah peserta", type: "number", min: 0 },
        { key: "pihak_luar", label: "Pihak luar yang terlibat", placeholder: "Damkar, klinik, pengelola kawasan" },
        { key: "jam_alarm", label: "Jam alarm dibunyikan", type: "time" },
        { key: "jam_berkumpul", label: "Jam semua di titik kumpul", type: "time" },
        { key: "target_menit", label: "Target waktu evakuasi (menit)", type: "number", min: 1 },
        { key: "hasil", label: "Penilaian", type: "select", options: HASIL_DRILL, required: true },
        { key: "temuan", label: "Temuan / kendala", type: "textarea" },
        { key: "rekomendasi", label: "Rekomendasi", type: "textarea" },
        { key: "foto", label: "Foto kegiatan", type: "file", accept: "image/*" },
      ]}
    />
  );
}
