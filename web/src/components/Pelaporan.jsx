// Pelaporan kecelakaan ke instansi: batas 2x24 jam ke Disnaker (Bentuk 3 KK2 A, Permenaker 03/MEN/1998)
// dan BPJS Ketenagakerjaan Tahap I / Tahap II (Permenaker 5/2021 jo. 1/2025). Setiap langkah wajib bukti.
import { useState } from "react";
import { api } from "../api";
import { BuktiDialog } from "./Bukti";
import { Badge, ErrorBox } from "./ui";

const LABEL_STATUS = {
  BERJALAN: "Belum dilaporkan", TERLAMBAT: "TERLAMBAT", SELESAI: "Selesai",
  TERLAMBAT_SELESAI: "Selesai (terlambat)", MENUNGGU: "Menunggu", TIDAK_PERLU: "Tidak perlu",
};
const TONE_STATUS = {
  BERJALAN: "warn", TERLAMBAT: "danger", SELESAI: "ok", TERLAMBAT_SELESAI: "warn", MENUNGGU: "mute", TIDAK_PERLU: "mute",
};
const BUKTI_LANGKAH = {
  DISNAKER: "Scan Bentuk 3 KK2 A yang sudah dicap / tanda terima Disnaker",
  BPJS_1: "Scan Formulir 3 KK1 / bukti kirim ke BPJS Ketenagakerjaan",
  DOKTER: "Scan surat keterangan dokter (Formulir 3b)",
  BPJS_2: "Scan laporan Tahap II / tanda terima BPJS Ketenagakerjaan",
};
const KONDISI_AKHIR = { SEMBUH: "Sembuh / STMB berakhir", CACAT_SEBAGIAN: "Cacat sebagian", CACAT_TOTAL: "Cacat total tetap", MENINGGAL: "Meninggal dunia" };

const waktuLokal = (s) => s ? new Date(s).toLocaleString("id-ID", { day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" }) : "-";
const sekarangLokal = () => { const d = new Date(); d.setSeconds(0, 0); return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16); };
export function sisaTeks(jam) {
  if (jam == null) return "";
  if (jam <= 0) return `lewat ${Math.ceil(-jam)} jam`;
  return jam < 1 ? "sisa < 1 jam" : `sisa ${Math.floor(jam)} jam`;
}

/** Badge ringkas untuk daftar insiden. */
export function BadgeLapor({ p, status }) {
  if (!p || (!p.wajib_lapor && !p.klaim_bpjs)) return <span className="muted small">-</span>;
  // laporan yang sudah ditutup tanpa catatan pelaporan (mis. data sebelum fitur ini) tidak lagi dihitung mundur
  if (p.perlu_tindakan && status === "SELESAI") return <Badge tone="mute" value="x" label="Tanpa catatan lapor" />;
  if (p.perlu_tindakan) {
    const telat = p.sisa_jam_terdekat != null && p.sisa_jam_terdekat <= 0;
    return <Badge tone={telat ? "danger" : "warn"} value="x" label={telat ? "Terlambat lapor" : `Lapor: ${sisaTeks(p.sisa_jam_terdekat)}`} />;
  }
  const menungguTahap2 = p.klaim_bpjs && p.langkah.some((x) => x.kunci === "DOKTER" && x.status === "MENUNGGU");
  if (menungguTahap2) return <Badge tone="info" value="x" label="Tahap II: tunggu dokter" />;
  return <Badge tone={p.ada_terlambat ? "warn" : "ok"} value="x" label={p.ada_terlambat ? "Lapor selesai (telat)" : "Lapor selesai"} />;
}

export default function PelaporanPanel({ inc, isHSE, onDone }) {
  const p = inc.pelaporan;
  const [catat, setCatat] = useState(null);
  const [atur, setAtur] = useState(false);
  const [error, setError] = useState(null);
  if (!p) return null;

  async function kirimAtur(body) {
    setError(null);
    try { onDone(await api(`/incidents/${inc.id}/atur-pelaporan/`, { method: "POST", body })); return true; }
    catch (e) { setError(e); return false; }
  }

  const tidakWajib = !p.wajib_lapor && !p.klaim_bpjs;
  return (
    <section className="panel panel-pad lapor-panel">
      <div className="lapor-head">
        <h2>Pelaporan ke instansi</h2>
        {isHSE && <button className="btn btn-sm" onClick={() => setAtur(!atur)}>{atur ? "Tutup" : "Atur kewajiban"}</button>}
      </div>
      <ErrorBox error={error} />
      {tidakWajib ? (
        <p className="small muted" style={{ margin: "4px 0 0" }}>
          {p.diatur_hse ? <>Dikecualikan oleh HSE. Alasan: {p.alasan_pengaturan || "-"}</>
            : "Kategori ini tidak termasuk kejadian yang wajib dilaporkan ke Disnaker / BPJS Ketenagakerjaan."}
        </p>
      ) : (
        <>
          <p className="small lapor-batas">
            Batas Tahap I: <b>{waktuLokal(p.batas_tahap1)}</b> (2×24 jam sejak kejadian)
            {p.batas_tahap2 && <> · Batas Tahap II: <b>{waktuLokal(p.batas_tahap2)}</b></>}
          </p>
          {p.diatur_hse && <p className="small muted">Diatur HSE: {p.alasan_pengaturan || "-"}</p>}
          <ol className="lapor-langkah">
            {p.langkah.filter((x) => x.status !== "TIDAK_PERLU").map((x) => (
              <li key={x.kunci} className={`lapor-${x.status.toLowerCase()}`}>
                <div className="lapor-baris">
                  <b>{x.label}</b>
                  <Badge tone={TONE_STATUS[x.status]} value="x"
                    label={x.status === "BERJALAN" || x.status === "TERLAMBAT" ? `${LABEL_STATUS[x.status]} · ${sisaTeks(x.sisa_jam)}`
                      : x.kunci === "DOKTER" && x.status === "MENUNGGU" ? "Menunggu surat dokter"
                      : x.kunci === "BPJS_2" && x.status === "MENUNGGU" ? "Setelah surat dokter" : LABEL_STATUS[x.status]} />
                </div>
                <div className="small muted">
                  {x.pada ? <>Dicatat {waktuLokal(x.pada)}{x.kunci === "DOKTER" && p.kondisi_akhir ? ` · ${KONDISI_AKHIR[p.kondisi_akhir]}` : ""}</>
                    : x.batas ? <>Batas {waktuLokal(x.batas)}</> : null}
                  {x.bukti && <> · <a href={x.bukti} target="_blank" rel="noreferrer">Lihat bukti</a></>}
                </div>
                {isHSE && !x.pada && x.status !== "MENUNGGU" && (
                  <button className="btn btn-sm btn-primary" style={{ marginTop: 6 }} onClick={() => setCatat(x)}>Catat &amp; unggah bukti</button>
                )}
                {isHSE && x.kunci === "DOKTER" && !x.pada && (
                  <button className="btn btn-sm" style={{ marginTop: 6 }} onClick={() => setCatat(x)}>Unggah surat dokter</button>
                )}
              </li>
            ))}
          </ol>
          {p.kelengkapan.length > 0 && (
            <div className="lapor-kelengkapan">
              <b className="small">Kelengkapan dokumen klaim JKK</b>
              {p.kelengkapan.map((k) => (
                <label key={k.kunci} className="small">
                  <input type="checkbox" checked={k.ada} disabled={!isHSE}
                    onChange={(e) => kirimAtur({ kelengkapan: { [k.kunci]: e.target.checked } })} /> {k.label}
                </label>
              ))}
            </div>
          )}
        </>
      )}
      {atur && <AturForm p={p} onSimpan={async (b) => { if (await kirimAtur(b)) setAtur(false); }} />}
      <p className="small muted lapor-dasar">Dasar: Permenaker No. 03/MEN/1998 (laporan ke Disnaker ≤ 2×24 jam, Bentuk 3 KK2 A);
        Permenaker No. 5/2021 jo. No. 1/2025 (BPJS Ketenagakerjaan Tahap I ≤ 2×24 jam; Tahap II ≤ 2×24 jam setelah surat keterangan dokter).</p>
      {catat && (
        <BuktiDialog
          judul={catat.label}
          penjelasan="Langkah ini baru tercatat setelah buktinya diunggah. Isi waktu sesuai waktu laporan benar-benar dikirim / diterima."
          labelFile={BUKTI_LANGKAH[catat.kunci]}
          isian={[
            { name: "waktu", label: catat.kunci === "DOKTER" ? "Tanggal surat keterangan dokter" : "Waktu dilaporkan", type: "datetime-local", wajib: true, nilai: sekarangLokal() },
            ...(catat.kunci === "DOKTER" ? [{ name: "kondisi_akhir", label: "Kondisi akhir korban", type: "select", options: KONDISI_AKHIR, wajib: true }] : []),
          ]}
          catatan={{ label: "Catatan (nomor tanda terima, petugas, dll.)" }}
          tombol="Unggah & catat"
          onBatal={() => setCatat(null)}
          onKirim={async (fd) => {
            fd.append("langkah", catat.kunci);
            onDone(await api(`/incidents/${inc.id}/pelaporan/`, { method: "POST", body: fd }));
            setCatat(null);
          }}
        />
      )}
    </section>
  );
}

function AturForm({ p, onSimpan }) {
  const ke = (v) => (v === "" ? null : v === "ya");
  const [wl, setWl] = useState("");
  const [kb, setKb] = useState("");
  const [alasan, setAlasan] = useState(p.alasan_pengaturan || "");
  const pilihan = (
    <>
      <option value="">Ikuti kategori</option><option value="ya">Ya, wajib</option><option value="tidak">Tidak (dikecualikan)</option>
    </>
  );
  return (
    <form className="lapor-atur" onSubmit={(e) => { e.preventDefault(); onSimpan({ wajib_lapor: ke(wl), klaim_bpjs: ke(kb), alasan }); }}>
      <label className="small">Wajib lapor Disnaker <select value={wl} onChange={(e) => setWl(e.target.value)}>{pilihan}</select></label>
      <label className="small">Laporan BPJS / klaim JKK <select value={kb} onChange={(e) => setKb(e.target.value)}>{pilihan}</select></label>
      <label className="small">Alasan (wajib bila dikecualikan)
        <textarea rows={2} value={alasan} onChange={(e) => setAlasan(e.target.value)}
          placeholder="mis. Dikonfirmasi pengawas Disnaker: kasus P3K cukup dicatat di buku register" /></label>
      <button className="btn btn-sm btn-primary">Simpan pengaturan</button>
    </form>
  );
}
