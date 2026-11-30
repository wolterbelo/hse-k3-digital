import { useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import { Badge, ErrorBox } from "../components/ui";
import { JENIS_SOS, fmtDateTime } from "../labels";

const STATUS = { AKTIF: "Belum direspon", DITANGANI: "Sedang ditangani", SELESAI: "Selesai", FALSE_ALARM: "Alarm palsu" };

export default function SOS() {
  const { isHSE } = useAuth();
  const [rows, setRows] = useState([]);
  const [error, setError] = useState(null);

  const load = () => api("/sos/").then((d) => setRows(d.results)).catch(setError);
  useEffect(() => { load(); const t = setInterval(load, 10000); return () => clearInterval(t); }, []);

  async function act(id, action, body) {
    try { await api(`/sos/${id}/${action}/`, { method: "POST", body }); load(); } catch (e) { setError(e); }
  }
  async function kirimSOS() {
    if (!confirm("Kirim sinyal darurat ke seluruh tim HSE, pengawas, dan manajemen?")) return;
    const send = (lat, lng) => api("/sos/", { method: "POST", body: { jenis: "LAINNYA", pesan: "Dikirim dari web dashboard", latitude: lat, longitude: lng } }).then(load).catch(setError);
    navigator.geolocation
      ? navigator.geolocation.getCurrentPosition((p) => send(p.coords.latitude.toFixed(7), p.coords.longitude.toFixed(7)), () => send())
      : send();
  }

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Tanggap darurat (SOS)</h1>
          <p>Sinyal dari tombol SOS aplikasi mobile dan alarm sensor gas. Halaman ini memuat ulang setiap 10 detik.</p>
        </div>
        <button className="btn btn-danger" onClick={kirimSOS}>Kirim SOS uji coba</button>
      </div>
      <ErrorBox error={error} />
      <div className="panel table-wrap">
        <table className="tbl">
          <thead><tr><th>Waktu</th><th>Kejadian</th><th>Dari</th><th>Respon</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {rows.map((s) => (
              <tr key={s.id} style={s.status === "AKTIF" ? { background: "var(--merah-bg)" } : undefined}>
                <td className="small">{fmtDateTime(s.created_at)}</td>
                <td>
                  <div style={{ fontWeight: 600 }}>{JENIS_SOS[s.jenis]}</div>
                  <div className="muted small" style={{ whiteSpace: "pre-line" }}>{s.pesan}</div>
                  {s.latitude && <a className="small" target="_blank" rel="noreferrer" href={`https://maps.google.com/?q=${s.latitude},${s.longitude}`}>Buka di Google Maps</a>}
                </td>
                <td>
                  {s.sumber === "IOT" ? `Sensor: ${s.device_nama}` : s.pelapor_nama}
                  {s.pelapor_hp && <div className="small"><a href={`tel:${s.pelapor_hp}`}>{s.pelapor_hp}</a></div>}
                  <div className="muted small">{s.lokasi}</div>
                </td>
                <td className="small">
                  {s.ditangani_oleh_nama ? <>{s.ditangani_oleh_nama}<br />{Math.round(s.waktu_respon_detik / 60)} menit</> : "-"}
                </td>
                <td><Badge value={s.status === "AKTIF" ? "KRITIS" : s.status} label={STATUS[s.status]} /></td>
                <td style={{ whiteSpace: "nowrap" }}>
                  {isHSE && s.status === "AKTIF" && <button className="btn btn-sm btn-danger" onClick={() => act(s.id, "tangani")}>Saya tangani</button>}
                  {isHSE && ["AKTIF", "DITANGANI"].includes(s.status) && <>
                    {" "}<button className="btn btn-sm" onClick={() => act(s.id, "selesai", { catatan: prompt("Catatan penanganan") || "" })}>Selesai</button>
                    {" "}<button className="btn btn-sm btn-ghost" onClick={() => act(s.id, "selesai", { false_alarm: true })}>Alarm palsu</button>
                  </>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length === 0 && <div className="empty">Tidak ada sinyal darurat. Semoga tetap begitu.</div>}
      </div>
    </>
  );
}
