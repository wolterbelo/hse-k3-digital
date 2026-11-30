import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Bar, BarChart, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { api } from "../api";
import IncidentMap from "../components/IncidentMap";
import SafetyBoard from "../components/SafetyBoard";
import { Badge, ErrorBox } from "../components/ui";
import { KATEGORI, STATUS_INSIDEN, fmtDate, fmtDateTime, fmtNum } from "../labels";

const INK = "#1d2a2e", KUNING = "#f2b705", MERAH = "#c62828", BIRU = "#1f5f8b";

export default function Dashboard() {
  const [tahun, setTahun] = useState(new Date().getFullYear());
  const [data, setData] = useState(null);
  const [points, setPoints] = useState([]);
  const [kp, setKp] = useState(null);
  const [error, setError] = useState(null);
  const nav = useNavigate();

  useEffect(() => {
    api("/dashboard/summary/", { params: { tahun } }).then(setData).catch(setError);
    api("/incidents/", { params: { ordering: "-waktu_kejadian" } }).then((d) => setPoints(d.results)).catch(() => {});
    api("/dashboard/kepatuhan/").then(setKp).catch(() => {});
  }, [tahun]);

  if (error) return <ErrorBox error={error} />;
  if (!data) return <div className="muted">Memuat dasbor...</div>;
  const k = data.kpi;
  const belumVerifikasi = data.per_status.DILAPORKAN || 0;

  const todo = [
    { n: k.sos_aktif, hot: true, t: "Alarm SOS aktif", d: "Segera respon dan konfirmasi penanganan", to: "/sos" },
    { n: belumVerifikasi, t: "Laporan belum diverifikasi", d: "Periksa dan tentukan tindak lanjut", to: "/insiden?status=DILAPORKAN" },
    { n: k.ptw_menunggu, t: "Izin kerja menunggu persetujuan", d: `${k.ptw_aktif} izin sedang aktif di lapangan`, to: "/ptw?status=DIAJUKAN,DISETUJUI_PENGAWAS" },
    { n: k.capa_terlambat, hot: true, t: "Tindakan perbaikan lewat tenggat", d: `${k.capa_terbuka} masih terbuka`, to: "/capa?terlambat=1" },
    { n: k.sertifikasi_akan_habis, t: "Sertifikat K3 habis dalam 60 hari", d: "AK3, SIO, P3K pekerja", to: "/sertifikat?jatuh_tempo=1" },
  ];

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Dasbor keselamatan kerja</h1>
          <p>Kondisi K3 perusahaan tahun {data.tahun}, diperbarui setiap kali halaman dibuka.</p>
        </div>
        <select value={tahun} onChange={(e) => setTahun(e.target.value)} style={{ width: "auto" }} aria-label="Tahun">
          {[0, 1, 2].map((i) => {
            const y = new Date().getFullYear() - i;
            return <option key={y} value={y}>{y}</option>;
          })}
        </select>
      </div>

      <div className="grid" style={{ gridTemplateColumns: "minmax(280px, 380px) 1fr", alignItems: "start" }}>
        <SafetyBoard days={k.hari_tanpa_lti} jamKerja={k.jam_kerja} lti={k.lti} tahun={data.tahun} />
        <section className="panel">
          <div className="panel-head"><h2>Perlu tindakan sekarang</h2></div>
          <ul className="todo">
            {todo.map((x) => (
              <li key={x.t}>
                <span className={`todo-n ${x.n === 0 ? "zero" : x.hot ? "hot" : ""}`}>{x.n}</span>
                <span><b>{x.t}</b><span className="muted small">{x.d}</span></span>
                {x.to && x.n > 0 ? <Link className="btn btn-sm" to={x.to}>Buka</Link> : <span />}
              </li>
            ))}
          </ul>
        </section>
      </div>

      {kp && <Kepatuhan kp={kp} />}

      <section className="panel" style={{ marginTop: 16 }}>
        <div className="rates">
          <Rate k="LTIFR" v={fmtNum(k.ltifr, 2)} d="LTI per 1 juta jam kerja" />
          <Rate k="Severity rate" v={fmtNum(k.severity_rate, 2)} d={`${k.hari_hilang} hari kerja hilang`} />
          <Rate k="TRIFR" v={fmtNum(k.trifr, 2)} d={`${k.recordable} kasus medis + LTI`} />
          <Rate k="Skor inspeksi" v={k.skor_inspeksi_30_hari == null ? "–" : `${fmtNum(k.skor_inspeksi_30_hari, 1)}%`} d="rata-rata 30 hari" />
          <Rate k="CAPA closed" v={k.capa_close_rate == null ? "–" : `${fmtNum(k.capa_close_rate, 1)}%`} d="tindakan terverifikasi" />
        </div>
      </section>

      <div className="grid" style={{ gridTemplateColumns: "1.6fr 1fr", marginTop: 16 }}>
        <section className="panel panel-pad">
          <h2>Laporan per bulan</h2>
          <p className="muted small" style={{ margin: "2px 0 10px" }}>
            Laporan bahaya yang tinggi adalah tanda budaya melapor yang sehat. Garis kuning: skor inspeksi rata-rata.
          </p>
          <ResponsiveContainer width="100%" height={280}>
            <ComposedChart data={data.tren_bulanan} margin={{ top: 6, right: 6, left: -18, bottom: 0 }}>
              <CartesianGrid stroke="#e3e6e1" vertical={false} />
              <XAxis dataKey="bulan" tick={{ fontSize: 12 }} />
              <YAxis yAxisId="n" allowDecimals={false} tick={{ fontSize: 12 }} />
              <YAxis yAxisId="s" orientation="right" domain={[0, 100]} tick={{ fontSize: 12 }} hide />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: 13 }} />
              <Bar yAxisId="n" dataKey="laporan_bahaya" name="Laporan bahaya & near miss" stackId="a" fill={INK} />
              <Bar yAxisId="n" dataKey="cedera" name="Cedera" stackId="a" fill={MERAH} />
              <Bar yAxisId="n" dataKey="lainnya" name="Lainnya" stackId="a" fill="#9aa6a3" radius={[3, 3, 0, 0]} />
              <Line yAxisId="s" dataKey="skor_inspeksi" name="Skor inspeksi (%)" stroke={KUNING} strokeWidth={3} dot={false} connectNulls />
            </ComposedChart>
          </ResponsiveContainer>
        </section>

        <section className="panel panel-pad">
          <h2>Jenis laporan</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart layout="vertical" data={data.per_kategori} margin={{ top: 10, right: 20, left: 10, bottom: 0 }}>
              <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} />
              <YAxis type="category" dataKey="kategori" width={120} tick={{ fontSize: 12 }}
                tickFormatter={(v) => KATEGORI[v] || v} />
              <Tooltip labelFormatter={(v) => KATEGORI[v] || v} />
              <Bar dataKey="jumlah" name="Jumlah" fill={BIRU} radius={[0, 3, 3, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </section>
      </div>

      <div className="grid" style={{ gridTemplateColumns: "1.6fr 1fr", marginTop: 16, alignItems: "start" }}>
        <section className="panel panel-pad">
          <h2 style={{ marginBottom: 10 }}>Peta lokasi laporan</h2>
          <IncidentMap points={points} onSelect={(p) => nav(`/insiden/${p.id}`)} />
        </section>
        <section className="panel">
          <div className="panel-head"><h2>Laporan terbaru</h2><Link to="/insiden" className="small">Semua laporan</Link></div>
          <table className="tbl">
            <tbody>
              {data.insiden_terbaru.map((i) => (
                <tr key={i.id} className="clickable" onClick={() => nav(`/insiden/${i.id}`)}>
                  <td>
                    <div style={{ fontWeight: 600 }}>{i.judul}</div>
                    <div className="muted small">{KATEGORI[i.kategori]}, {i.lokasi || "-"}, {fmtDateTime(i.waktu_kejadian)}</div>
                  </td>
                  <td><Badge value={i.status} label={STATUS_INSIDEN[i.status]} /></td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="panel-pad" style={{ borderTop: "1px solid var(--line)" }}>
            <h3 style={{ marginBottom: 6 }}>Lokasi paling sering</h3>
            {data.top_lokasi.map((l) => (
              <div key={l.lokasi} style={{ display: "flex", justifyContent: "space-between" }} className="small">
                <span>{l.lokasi}</span><b>{l.jumlah}</b>
              </div>
            ))}
          </div>
        </section>
      </div>
    </>
  );
}

function Kepatuhan({ kp }) {
  const items = [
    { n: kp.sertifikat_kadaluarsa, hot: true, t: "Sertifikat kadaluarsa", d: `${kp.sertifikat_segera} habis ≤ 60 hari`, to: "/sertifikat" },
    { n: kp.mcu_terlewat, hot: true, t: "MCU terlewat", d: `${kp.mcu_segera} jatuh tempo ≤ 30 hari, ${kp.mcu_tidak_laik} tidak laik`, to: "/kesehatan" },
    { n: kp.apd_jatuh_tempo, t: "APD waktunya diganti", d: `${kp.apd_belum_diterima} belum dikonfirmasi penerima`, to: "/apd" },
    { n: kp.limbah_melewati, hot: true, t: "Limbah B3 melewati batas simpan", d: `${kp.limbah_segera} jenis ≤ 14 hari`, to: "/limbah" },
    { n: kp.dokumen_perlu_tinjau, t: "Dokumen / izin perlu ditinjau", d: "Prosedur, riksa uji, izin", to: "/dokumen-smk3" },
    { n: kp.hiradc_risiko_tinggi, t: "Risiko tinggi & ekstrem di HIRADC", d: `${kp.hiradc_draft} HIRADC masih draft`, to: "/hiradc" },
    { n: kp.lingkungan_tidak_memenuhi, hot: true, t: "Pengukuran lingkungan > NAB", d: "12 bulan terakhir", to: "/kesehatan" },
  ];
  return (
    <section className="panel" style={{ marginTop: 16 }}>
      <div className="panel-head">
        <h2>Kepatuhan K3</h2>
        <span className="muted small">
          Toolbox bulan ini: <b>{kp.toolbox_bulan_ini}</b> · Pelatihan: <b>{fmtNum(kp.pelatihan_jam_orang_bulan_ini, 1)}</b> jam-orang ·
          Simulasi terakhir: <b>{kp.drill_terakhir ? fmtDate(kp.drill_terakhir) : "belum ada"}</b> ·
          Rapat P2K3 terakhir: <b>{kp.rapat_p2k3_terakhir ? fmtDate(kp.rapat_p2k3_terakhir) : "belum ada"}</b>
        </span>
      </div>
      <ul className="todo todo-grid">
        {items.map((x) => (
          <li key={x.t}>
            <span className={`todo-n ${x.n === 0 ? "zero" : x.hot ? "hot" : ""}`}>{x.n}</span>
            <span><b>{x.t}</b><span className="muted small">{x.d}</span></span>
            {x.n > 0 ? <Link className="btn btn-sm" to={x.to}>Buka</Link> : <span />}
          </li>
        ))}
      </ul>
    </section>
  );
}

function Rate({ k, v, d }) {
  return (
    <div className="rate">
      <div className="k">{k}</div>
      <div className="v">{v}</div>
      <div className="d">{d}</div>
    </div>
  );
}
