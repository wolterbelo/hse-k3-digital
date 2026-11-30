import { Link } from "react-router-dom";
import { JENIS_SOS, fmtDateTime } from "../labels";

export default function SOSBanner({ alerts }) {
  const aktif = alerts.filter((a) => a.status === "AKTIF");
  if (!aktif.length) return null;
  const a = aktif[0];
  return (
    <div className="sos-banner" role="alert">
      <span className="pulse" aria-hidden />
      <b>SOS {JENIS_SOS[a.jenis] || a.jenis}</b>
      <span>
        {a.pelapor_nama || a.device_nama || "Sistem"}, {a.lokasi || "lokasi GPS"}, {fmtDateTime(a.created_at)}
        {aktif.length > 1 && ` (+${aktif.length - 1} lainnya)`}
      </span>
      <Link className="btn btn-sm" to="/sos" style={{ marginLeft: "auto" }}>Tangani sekarang</Link>
    </div>
  );
}
