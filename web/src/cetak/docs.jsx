// Isi setiap dokumen standar K3. Setiap fungsi menerima:
//   d     : data dari API (null = formulir kosong untuk diisi tangan)
//   prof  : profil perusahaan (kop, P2K3, kebijakan)
//   meta  : entri katalog (kode, judul, dasar hukum)
import {
  ALASAN_APD, ELEMEN_SMK3, JENIS_RIWAYAT_DOK, FAKTOR_LK, HASIL_DRILL, JENIS_DOK, JENIS_DRILL, JENIS_MCU, JENIS_PELATIHAN, KATEGORI,
  KATEGORI_APD, KELAIKAN, KEPARAHAN, POSISI_P2K3, STATUS_DOK_SMK3, STATUS_LIMBAH, TINGKAT_RISIKO,
  UNSUR_P2K3,
} from "../labels";
import { Catatan, KV, Kop, Kotak, Seksi, Tabel, Teks, Ttd, angka, jam, tgl } from "./PrintShell";

const Dasar = ({ meta }) => <Catatan>Acuan: {meta.dasar}</Catatan>;

// ---------------------------------------------------------------------------
function Kebijakan({ prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} />
      <div className="doc-kebijakan">
        <h2>KEBIJAKAN KESELAMATAN DAN KESEHATAN KERJA</h2>
        <p>{prof.nama} yang bergerak di bidang {(prof.kbli || "............................").replace(/^\d+\s*-\s*/, "")} menyadari bahwa
          keselamatan dan kesehatan kerja merupakan bagian yang tidak terpisahkan dari kegiatan usaha.</p>
        <div className="doc-teks">{prof.kebijakan_k3 || "(Isi teks kebijakan K3 di menu Pustaka dokumen > Profil perusahaan)"}</div>
      </div>
      <Ttd kota="" items={[{ peran: "", nama: prof.pimpinan, jabatan: prof.jabatan_pimpinan, tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function Hiradc({ d, prof, meta }) {
  const items = d?.items || [];
  return (
    <>
      <Kop prof={prof} meta={{ ...meta, revisi: d ? String(d.revisi).padStart(2, "0") : undefined }} nomor={d?.nomor} tanggal={d?.tanggal} />
      <KV cols={3} rows={[["Departemen", d?.departemen], ["Area / lokasi", d?.area], ["Tinjau ulang", tgl(d?.tanggal_tinjau)]]} />
      <Tabel kecil kosong={d ? 0 : 10} rows={items}
        kolom={[
          { label: "Kegiatan", w: "10%" }, { label: "R/NR/D", w: "4%", c: 1 }, { label: "Bahaya", w: "10%" },
          { label: "Risiko / dampak", w: "10%" }, { label: "P", w: "3%", c: 1 }, { label: "K", w: "3%", c: 1 },
          { label: "Tingkat risiko", w: "7%", c: 1 }, { label: "Pengendalian yang ada", w: "12%" },
          { label: "Rekomendasi pengendalian", w: "13%" }, { label: "Hierarki", w: "7%" }, { label: "P'", w: "3%", c: 1 },
          { label: "K'", w: "3%", c: 1 }, { label: "Risiko sisa", w: "7%", c: 1 }, { label: "PIC", w: "6%" },
          { label: "Peraturan", w: "7%" },
        ]}
        render={(r) => [r.kegiatan, r.kondisi, r.bahaya, r.risiko, r.peluang, r.keparahan,
          r.skor ? `${r.skor} ${TINGKAT_RISIKO[r.tingkat]}` : "", r.pengendalian, r.rekomendasi, r.hierarki,
          r.peluang_sisa, r.keparahan_sisa, r.skor_sisa ? `${r.skor_sisa} ${TINGKAT_RISIKO[r.tingkat_sisa]}` : "", r.pic, r.regulasi]}
      />
      <div className="doc-legenda">
        <div><b>Kondisi:</b> R = rutin, NR = non-rutin, D = darurat. <b>P</b> = peluang, <b>K</b> = keparahan (1-5), P'/K' = setelah pengendalian.</div>
        <div><b>Peluang:</b> 1 hampir tidak mungkin, 2 jarang, 3 mungkin, 4 sering, 5 hampir pasti.
          <b> Keparahan:</b> 1 tidak signifikan, 2 ringan (P3K), 3 sedang (perawatan medis), 4 berat (hilang hari kerja/cacat), 5 fatal.</div>
        <div><b>Tingkat risiko (P x K):</b> 1-4 Rendah, 5-9 Sedang, 10-16 Tinggi (perlu pengendalian tambahan sebelum kerja), 20-25 Ekstrem (pekerjaan dihentikan sampai risiko diturunkan).
          <b> Hierarki:</b> eliminasi, substitusi, rekayasa teknik, administrasi, APD.</div>
      </div>
      <Ttd items={[
        { peran: "Disusun oleh", nama: d?.dibuat_oleh_nama, jabatan: "", tanggal: tgl(d?.tanggal) },
        { peran: "Diperiksa oleh", nama: "", jabatan: "Ahli K3 / Sekretaris P2K3", tanggal: "" },
        { peran: "Disetujui oleh", nama: d?.disetujui_oleh_nama, jabatan: "", tanggal: tgl(d?.disetujui_pada) },
      ]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function Jsa({ d, prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.tanggal} />
      <KV cols={2} rows={[
        ["Nama pekerjaan", d?.pekerjaan], ["Lokasi", d?.lokasi],
        ["Departemen", d?.departemen], ["No. PTW terkait", d?.ptw_nomor],
      ]} />
      <KV rows={[["APD wajib", d?.apd?.join(", ")], ["Peralatan", d?.peralatan]]} labelWidth="18%" />
      <Tabel kosong={d ? 0 : 8} rows={d?.langkah || []}
        kolom={[{ label: "Urutan langkah pekerjaan", w: "28%" }, { label: "Potensi bahaya", w: "26%" },
          { label: "Pengendalian / cara kerja aman", w: "32%" }, { label: "Pelaksana", w: "12%" }]}
        render={(r) => [r.langkah, r.bahaya, r.pengendalian, r.pic]} />
      <Ttd items={[
        { peran: "Disusun oleh", nama: d?.dibuat_oleh_nama, jabatan: "Pengawas pekerjaan", tanggal: tgl(d?.tanggal) },
        { peran: "Diperiksa oleh", nama: "", jabatan: "Petugas / Ahli K3", tanggal: "" },
        { peran: "Disetujui oleh", nama: d?.disetujui_oleh_nama, jabatan: "", tanggal: tgl(d?.disetujui_pada) },
      ]} />
      <Seksi judul="Pekerja yang telah memahami JSA ini">
        <Tabel kosong={6} rows={[]} kolom={[{ label: "Nama", w: "45%" }, { label: "Jabatan / perusahaan", w: "35%" }, { label: "Paraf", w: "16%" }]} render={() => []} />
      </Seksi>
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
const JENIS_PTW_CETAK = {
  PANAS: "Pekerjaan panas", KETINGGIAN: "Bekerja di ketinggian", RUANG_TERBATAS: "Ruang terbatas",
  LISTRIK: "Listrik / LOTO", PENGGALIAN: "Penggalian", ANGKAT_BERAT: "Pengangkatan berat",
  BAHAN_KIMIA: "Bahan kimia berbahaya", UMUM: "Pekerjaan umum",
};
const SYARAT_PTW = [
  "JSA telah dibuat dan dipahami seluruh pekerja", "Area kerja telah diberi barikade dan rambu",
  "Peralatan kerja telah diperiksa dan layak pakai", "APD sesuai dan dipakai seluruh pekerja",
  "APAR tersedia di area kerja (pekerjaan panas)", "Isolasi energi / LOTO terpasang (bila perlu)",
  "Pengukuran gas dilakukan (ruang terbatas)", "Petugas pengawas / fire watch / standby person ditunjuk",
];
function Ptw({ d, prof, meta }) {
  const ap = (t) => d?.approvals?.find((a) => a.tahap === t);
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.created_at} />
      <Seksi no="A" judul="Jenis pekerjaan">
        <div className="doc-pilihan">{Object.entries(JENIS_PTW_CETAK).map(([k, l]) => <Kotak key={k} on={d?.jenis_pekerjaan === k}>{l}</Kotak>)}</div>
      </Seksi>
      <Seksi no="B" judul="Data pekerjaan">
        <KV cols={2} rows={[
          ["Uraian pekerjaan", d?.judul], ["Lokasi", d?.lokasi],
          ["Pemohon", d?.pemohon_nama], ["Kontraktor", d?.kontraktor],
          ["Mulai", d ? `${tgl(d.mulai)} ${jam(d.mulai)}` : ""], ["Selesai", d ? `${tgl(d.selesai)} ${jam(d.selesai)}` : ""],
          ["Jumlah pekerja", d?.jumlah_pekerja], ["Status", d?.status_display],
        ]} />
        {d?.deskripsi && <div className="doc-teks">{d.deskripsi}</div>}
      </Seksi>
      <Seksi no="C" judul="Identifikasi bahaya, pengendalian, dan APD">
        <KV rows={[["Potensi bahaya", d?.bahaya?.join(", ")], ["Pengendalian", d?.pengendalian?.join(", ")], ["APD wajib", d?.apd?.join(", ")]]} labelWidth="20%" />
      </Seksi>
      <Seksi no="D" judul="Pemeriksaan sebelum pekerjaan dimulai">
        <Tabel rows={SYARAT_PTW} kolom={[{ label: "Persyaratan", w: "70%" }, { label: "Ya", w: "8%", c: 1 }, { label: "Tidak / N.A.", w: "14%", c: 1 }]} render={(r) => [r, "", ""]} />
      </Seksi>
      <Seksi no="E" judul="Persetujuan">
        <Ttd items={[
          { peran: "Pemohon", nama: d?.pemohon_nama, jabatan: "", tanggal: tgl(d?.created_at) },
          { peran: "Tahap 1 - Pengawas", nama: ap("PENGAWAS")?.approver_nama, jabatan: ap("PENGAWAS")?.keputusan || "", tanggal: tgl(ap("PENGAWAS")?.created_at) },
          { peran: "Tahap 2 - HSE", nama: ap("HSE")?.approver_nama, jabatan: ap("HSE")?.keputusan || "", tanggal: tgl(ap("HSE")?.created_at) },
        ]} />
      </Seksi>
      <Seksi no="F" judul="Penutupan izin">
        <KV rows={[["Ditutup pada", d?.ditutup_pada ? `${tgl(d.ditutup_pada)} ${jam(d.ditutup_pada)}` : ""], ["Catatan penutupan (area bersih & aman)", d?.catatan_penutupan]]} />
      </Seksi>
      <Catatan>Izin hanya berlaku untuk pekerjaan, lokasi, dan waktu yang tercantum. Salinan izin wajib berada di lokasi kerja selama pekerjaan berlangsung.</Catatan>
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
// Format "Sertifikat Isolasi Energi" (mengikuti contoh formulir yang dipakai perusahaan)
const Op = ({ children }) => <span className="loto-op"><i />{children}</span>;
const PERNYATAAN = {
  aktifIso: ["Instalasi tersebut di atas sudah terisolasi dengan baik dari sumber energi dan sudah dilakukan pengujian atas keberhasilan isolasi.",
    "LOTO sudah dilakukan dan anak kunci gembok disimpan di ......................................................................",
    "Titik-titik isolasi dan langkah pencegahan yang dilakukan sudah dijelaskan kepada pihak terkait."],
  aktifArea: ["Isolasi dan kontrol yang dilakukan sudah sesuai dengan kebutuhan pekerjaan dan sudah diketahui oleh pihak-pihak terkait pekerjaan.",
    "Isolasi dan kontrol yang dilakukan sudah diuji dan memenuhi kriteria keselamatan.",
    "Peralatan dinyatakan aman untuk dilakukan pekerjaan atasnya.",
    "Titik-titik isolasi dan langkah pencegahan yang dilakukan sudah dijelaskan kepada pihak terkait."],
  batalArea: ["Pekerjaan berkaitan dengan isolasi dalam sertifikat ini sudah selesai.",
    "Pekerjaan dalam izin kerja terkait sertifikat isolasi ini sudah diamankan dari lokasi kerja dan dinyatakan selesai.",
    "Isolasi dan kontrol dalam sertifikat ini dapat dilepaskan; instalasi dikembalikan ke kondisi normal.",
    "Pelepasan titik-titik isolasi dan langkah pencegahan yang dilakukan sudah dijelaskan kepada pihak terkait."],
  batalIso: ["Isolasi atas instalasi tersebut di atas sudah dilepaskan, sumber energi sudah tersambung dan sudah diuji untuk operasi normal.",
    "LOTO sudah dibatalkan dan peralatannya (gembok, tag) dikembalikan untuk disimpan.",
    "Titik-titik isolasi dan langkah pencegahan telah dibatalkan dan dijelaskan kepada pihak terkait."],
};
function Pernyataan({ butir, peran }) {
  return (
    <div className="loto-nyata">
      <div className="loto-nyata-cek"><i /></div>
      <div className="loto-nyata-isi">Dengan ini saya menyatakan bahwa:<ol>{butir.map((t) => <li key={t}>{t}</li>)}</ol></div>
      <div className="loto-nyata-ttd"><b>{peran}:</b><span>Nama: ..............................<br />Tgl: .............. Jam: ..........</span></div>
    </div>
  );
}
function TabelIsolasi({ jenis }) {
  const mek = jenis === "mek";
  return (
    <>
      <table className="doc-tbl kecil loto-tbl">
        <thead>
          <tr>
            <th style={{ width: "12%" }}>Kontrol</th><th style={{ width: "13%" }}>Lokasi / No. ID</th>
            <th style={{ width: "13%" }}>{mek ? "Blind" : "Switch"}</th><th style={{ width: "14%" }}>{mek ? "Valve" : "Fuse / Breaker"}</th>
            <th style={{ width: "15%" }}>Test</th><th style={{ width: "9%" }}>Tagging</th><th style={{ width: "10%" }}>No. Padlock</th><th>Catatan</th>
          </tr>
        </thead>
        <tbody>
          {[1, 2, 3, 4].map((n) => (
            <tr key={n}>
              <td /><td />
              <td className="c">{mek ? <><Op>Ya</Op><Op>Tidak</Op></> : <><Op>ON</Op><Op>OFF</Op></>}</td>
              <td className="c">{mek ? <><Op>Buka</Op><Op>Tutup</Op></> : <span className="loto-amp">....... / ....... A</span>}</td>
              <td className="c"><Op>OK</Op><Op>Not OK</Op></td><td /><td /><td />
            </tr>
          ))}
        </tbody>
      </table>
      <div className="loto-lain">Kontrol lainnya:</div>
    </>
  );
}
function Loto({ d, prof, meta }) {
  return (
    <div className="loto">
      <Kop prof={prof} meta={meta} nomor={d ? `LOTO/${d.nomor}` : ""} tanggal={d?.mulai} />
      <div className="loto-ref"><span>Ref. izin kerja (PTW): <b>{d?.nomor || "......................"}</b></span><span>No. sertifikat: <b>{d ? `LOTO/${d.nomor}` : "......................"}</b></span></div>

      <div className="loto-bar">I. IDENTITAS PERALATAN DAN ISOLASI</div>
      <table className="doc-tbl kecil loto-id">
        <tbody>
          <tr>
            <td style={{ width: "37%" }}><span>Tanggal:</span> {d ? `${tgl(d.mulai)} ${jam(d.mulai)}` : ""}</td>
            <td style={{ width: "37%" }}><span>Lokasi:</span> {d?.lokasi || ""}</td>
            <td rowSpan={4} className="loto-jenis">
              <b>Jenis isolasi</b>
              <Kotak>Mekanikal</Kotak><Kotak>Elektrikal</Kotak><br /><Kotak>Instrument</Kotak><Kotak>Automation</Kotak>
              <b style={{ marginTop: 3 }}>Durasi isolasi</b>
              <Kotak>Waktu kerja</Kotak><Kotak>Waktu panjang</Kotak>
            </td>
          </tr>
          <tr><td><span>ID peralatan:</span></td><td><span>Deskripsi peralatan:</span></td></tr>
          <tr><td colSpan={2} style={{ height: "9mm" }}><span>Deskripsi isolasi / pekerjaan:</span> {d?.judul || ""}</td></tr>
          <tr><td style={{ height: "7mm" }}><span>Area authority:</span></td><td><span>Isolation authority:</span></td></tr>
        </tbody>
      </table>

      <div className="loto-bar">II.A. ISOLASI MEKANIKAL</div>
      <TabelIsolasi jenis="mek" />
      <div className="loto-bar">II.B. ISOLASI ELEKTRIKAL</div>
      <TabelIsolasi jenis="el" />

      <div className="loto-bar">III. PENGAKTIFAN ISOLASI</div>
      <Pernyataan butir={PERNYATAAN.aktifIso} peran="Isolation authority" />
      <Pernyataan butir={PERNYATAAN.aktifArea} peran="Area authority" />
      <div className="loto-bar">IV. PEMBATALAN ISOLASI</div>
      <Pernyataan butir={PERNYATAAN.batalArea} peran="Area authority" />
      <Pernyataan butir={PERNYATAAN.batalIso} peran="Isolation authority" />

      <div className="loto-distribusi">
        <span>Distribusi:</span><Kotak>Asli - Pemohon izin</Kotak><Kotak>Salinan - Dept. terkait</Kotak><Kotak>Salinan - HSE</Kotak>
      </div>
      <Catatan>Isolation authority = orang berwenang yang melakukan isolasi &amp; LOTO. Area authority = penanggung jawab area / peralatan. Satu gembok satu orang; gembok hanya dilepas pemiliknya. Acuan: PP 50/2012 elemen 6; Permenaker 12/2015; Permenaker 38/2016; OSHA 29 CFR 1910.147.</Catatan>
    </div>
  );
}

// ---------------------------------------------------------------------------
const HASIL = { SESUAI: "Sesuai", TIDAK_SESUAI: "Tidak sesuai", NA: "N.A." };
function Inspeksi({ d, prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.tanggal} />
      <KV cols={2} rows={[["Jenis inspeksi", d?.tipe_display], ["Lokasi", d?.lokasi], ["Inspektur", d?.inspektur_nama],
        ["Waktu", d ? `${tgl(d.tanggal)} ${jam(d.tanggal)}` : ""], ["Skor", d ? `${angka(d.skor, 1)}%` : ""], ["Jumlah temuan", d?.jumlah_temuan]]} />
      <Tabel kosong={d ? 0 : 15} rows={d?.checklist_json || []}
        kolom={[{ label: "Item pemeriksaan", w: "48%" }, { label: "Sesuai", w: "8%", c: 1 }, { label: "Tidak", w: "8%", c: 1 }, { label: "N.A.", w: "7%", c: 1 }, { label: "Catatan / temuan", w: "25%" }]}
        render={(r) => [r.item, r.hasil === "SESUAI" ? "✓" : "", r.hasil === "TIDAK_SESUAI" ? "✓" : "", r.hasil === "NA" ? "✓" : "", r.catatan]} />
      <Seksi judul="Catatan umum"><Teks n={2}>{d?.catatan}</Teks></Seksi>
      <Catatan>Skor = jumlah item sesuai / (sesuai + tidak sesuai) x 100%. Setiap item tidak sesuai menjadi tindakan perbaikan (CAPA) dengan PIC dan tenggat.</Catatan>
      <Ttd items={[{ peran: "Inspektur", nama: d?.inspektur_nama, jabatan: "", tanggal: tgl(d?.tanggal) },
        { peran: "Penanggung jawab area", nama: "", jabatan: "", tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function KartuApar({ prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} />
      <KV cols={3} rows={[["No. / kode APAR", ""], ["Lokasi", ""], ["Jenis media", ""], ["Kapasitas", ""], ["Merek", ""], ["Tgl. pengisian", ""]]} />
      <Seksi judul="Pemeriksaan bulanan / 6 bulanan">
        <Tabel kecil kosong={12} rows={[]} kolom={[{ label: "Tanggal", w: "11%" }, { label: "Tekanan / berat", w: "11%" }, { label: "Segel & pin", w: "9%" }, { label: "Selang & nozzle", w: "10%" }, { label: "Tabung & label", w: "10%" }, { label: "Akses & tanda", w: "10%" }, { label: "Keterangan / tindakan", w: "22%" }, { label: "Paraf", w: "10%" }]} render={() => []} />
      </Seksi>
      <Seksi judul="Pemeriksaan 12 bulanan (bagian dalam)">
        <Tabel kecil kosong={3} rows={[]} kolom={[{ label: "Tanggal", w: "12%" }, { label: "Isi tabung", w: "12%" }, { label: "Pipa pancar & saringan", w: "15%" }, { label: "Ulir & paking", w: "12%" }, { label: "Karat dalam", w: "11%" }, { label: "Cartridge gas", w: "12%" }, { label: "Pemeriksa", w: "14%" }]} render={() => []} />
      </Seksi>
      <Catatan>Isi dengan ✓ (baik) atau ✗ (tidak baik). APAR diperiksa 2 kali setahun: 6 bulanan dan 12 bulanan. Kerusakan segera diperbaiki atau APAR diganti. Puncak APAR paling tinggi 1,2 m dari lantai, jarak antar APAR paling jauh 15 m, tanda segitiga merah dipasang 125 cm di atas lantai tepat di atas APAR. APAR CO2 diisi ulang bila beratnya berkurang 10% atau lebih.</Catatan>
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function Apd({ d, prof, meta, extra }) {
  const riwayat = extra?.riwayat || [];
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.tanggal_serah} />
      <KV cols={2} rows={[["Nama penerima", d?.penerima_nama], ["Departemen", d?.departemen], ["Diserahkan oleh", d?.diserahkan_oleh_nama], ["", ""]]} />
      <Tabel kosong={d ? 0 : 12} rows={d ? riwayat : []}
        kolom={[{ label: "Tanggal", w: "12%" }, { label: "Jenis APD", w: "24%" }, { label: "Merek / ukuran", w: "16%" }, { label: "Jml", w: "6%", c: 1 }, { label: "Alasan", w: "14%" }, { label: "Ganti berikutnya", w: "12%" }, { label: "Tanda terima", w: "12%" }]}
        render={(r) => [tgl(r.tanggal_serah), `${r.nama_item} (${KATEGORI_APD[r.kategori]})`, [r.merek_tipe, r.ukuran].filter(Boolean).join(" / "), r.jumlah, ALASAN_APD[r.alasan], tgl(r.ganti_berikut), r.diterima_pada ? `Dikonfirmasi ${tgl(r.diterima_pada)}` : ""]} />
      <Catatan>Dengan menandatangani kartu ini, pekerja menyatakan telah menerima APD dalam kondisi baik, telah diberi petunjuk cara pemakaian, dan wajib memakai serta merawatnya selama bekerja. APD yang rusak atau hilang segera dilaporkan untuk diganti. APD disediakan perusahaan tanpa dipungut biaya.</Catatan>
      <Ttd items={[{ peran: "Yang menyerahkan", nama: d?.diserahkan_oleh_nama, jabatan: "", tanggal: tgl(d?.tanggal_serah) },
        { peran: "Yang menerima", nama: d?.penerima_nama, jabatan: "", tanggal: tgl(d?.diterima_pada) }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
const CEDERA = ["FIRST_AID", "MEDICAL", "LTI", "FATALITY"];
function LaporanKecelakaan({ d, prof, meta }) {
  const waktu = d?.waktu_kejadian;
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.created_at} />
      {/* Ruang isian instansi: kolom isian dibuat lebar dan cukup tinggi untuk ditulis tangan */}
      <table className="doc-kantor">
        <colgroup><col style={{ width: "19%" }} /><col style={{ width: "31%" }} /><col style={{ width: "19%" }} /><col style={{ width: "31%" }} /></colgroup>
        <tbody>
          <tr><th colSpan={4}>DIISI OLEH KANTOR DINAS TENAGA KERJA / BPJS KETENAGAKERJAAN</th></tr>
          <tr><td className="lbl">No. laporan</td><td /><td className="lbl">Tanggal diterima</td><td /></tr>
          <tr><td className="lbl">No. kecelakaan</td><td /><td className="lbl">No. agenda BPJS Ketenagakerjaan</td><td /></tr>
          <tr className="ttd"><td className="lbl">Petugas penerima (nama &amp; paraf)</td><td /><td className="lbl">Cap / stempel instansi</td><td /></tr>
        </tbody>
      </table>
      <Seksi no="1" judul="Data perusahaan">
        <KV rows={[["Nama perusahaan", prof.nama], ["Alamat", prof.alamat], ["Telepon", prof.telepon],
          ["Jenis usaha", prof.kbli], ["Jumlah tenaga kerja", `${angka(prof.jumlah_tenaga_kerja_l)} laki-laki, ${angka(prof.jumlah_tenaga_kerja_p)} perempuan`],
          ["No. pendaftaran BPJS Ketenagakerjaan", prof.no_bpjs_ketenagakerjaan]]} labelWidth="34%" />
      </Seksi>
      <Seksi no="2" judul="Data tenaga kerja yang mengalami kecelakaan">
        <KV cols={2} rows={[["Nama", d?.nama_korban], ["No. induk karyawan", ""], ["Tempat, tgl. lahir", ""], ["Alamat", ""],
          ["Jabatan / pekerjaan", ""], ["Unit / bagian", ""]]} />
      </Seksi>
      <Seksi no="3" judul="Tempat dan waktu kecelakaan">
        <KV cols={2} rows={[["Tempat kejadian", d?.lokasi], ["Tanggal", tgl(waktu)], ["Jam", jam(waktu)], ["No. laporan internal", d?.nomor]]} />
      </Seksi>
      <Seksi no="4" judul="Uraian kejadian">
        <KV rows={[["Bagaimana kecelakaan terjadi", d?.deskripsi], ["Pekerjaan yang sedang dilakukan", ""],
          ["Saksi-saksi", ""], ["Mesin / alat / bahan / keadaan penyebab", ""], ["Faktor penyebab (bila penyakit akibat kerja)", ""]]} labelWidth="34%" />
      </Seksi>
      <Seksi no="5" judul="Akibat kecelakaan">
        <div className="doc-pilihan">
          <Kotak on={d?.kategori === "FATALITY"}>Meninggal dunia</Kotak>
          <Kotak on={["LTI", "MEDICAL"].includes(d?.kategori)}>Luka berat / perawatan medis</Kotak>
          <Kotak on={d?.kategori === "FIRST_AID"}>Luka ringan (P3K)</Kotak>
          <Kotak on={false}>Penyakit akibat kerja</Kotak>
          <Kotak on={d && !CEDERA.includes(d.kategori)}>Tanpa korban ({d && !CEDERA.includes(d.kategori) ? KATEGORI[d.kategori] : "kerusakan / kejadian berbahaya"})</Kotak>
        </div>
        <KV rows={[["Bagian tubuh yang cedera", ""], ["Keadaan setelah pemeriksaan pertama", ""], ["Tempat perawatan", ""],
          ["Pemberi P3K", ""], ["Dokter yang merawat / mendiagnosis", ""]]} labelWidth="34%" />
      </Seksi>
      <Seksi no="6" judul="Kejadian berbahaya lain di tempat kerja">
        <div className="doc-pilihan"><Kotak on={d?.kategori === "FIRE"}>Kebakaran</Kotak><Kotak>Peledakan</Kotak><Kotak>Bahaya pembuangan limbah</Kotak><Kotak>Runtuhan / lainnya</Kotak></div>
      </Seksi>
      <Seksi no="7" judul="Perkiraan kerugian">
        <KV cols={2} rows={[["Waktu kerja hilang (hari orang)", d?.hari_hilang || ""], ["Kerugian material (Rp)", ""]]} />
      </Seksi>
      <Seksi no="8" judul="Upah tenaga kerja per bulan">
        <KV cols={2} rows={[["Upah pokok", "Rp"], ["Tunjangan tetap", "Rp"], ["Penghasilan lain", "Rp"], ["Jumlah", "Rp"]]} />
      </Seksi>
      <Seksi no="9" judul="Pencatatan">
        <div className="doc-pilihan"><Kotak on={!!d}>Dicatat dalam buku / register kecelakaan</Kotak><span>Nomor urut: {d?.nomor || "............"}</span></div>
      </Seksi>
      <Ttd items={[{ peran: "Pengusaha / pengurus", nama: prof.pimpinan, jabatan: prof.jabatan_pimpinan, tanggal: "" }]} />
      <Catatan>Laporan disampaikan secara tertulis kepada kantor dinas yang membidangi ketenagakerjaan setempat paling lambat 2 x 24 jam sejak kecelakaan terjadi (boleh didahului laporan lisan). Kewajiban melapor berlaku untuk kecelakaan kerja, kebakaran, peledakan, bahaya pembuangan limbah, dan kejadian berbahaya lainnya. Bila dinas atau BPJS Ketenagakerjaan menyediakan formulir / kanal resmi, gunakan isian ini sebagai bahan pengisiannya.</Catatan>
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function Investigasi({ d, prof, meta, extra }) {
  const capa = extra?.capa || [];
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.waktu_kejadian} />
      <Seksi no="1" judul="Data kejadian">
        <KV cols={2} rows={[["Kategori", d?.kategori_display], ["Tingkat keparahan", KEPARAHAN[d?.tingkat_keparahan]],
          ["Lokasi", d?.lokasi], ["Waktu kejadian", d ? `${tgl(d.waktu_kejadian)} ${jam(d.waktu_kejadian)}` : ""],
          ["Pelapor", d?.pelapor_nama], ["Korban", d?.nama_korban], ["Hari kerja hilang", d?.hari_hilang], ["Status", d?.status_display]]} />
      </Seksi>
      <Seksi no="2" judul="Kronologi kejadian"><Teks n={4}>{d?.deskripsi}</Teks></Seksi>
      <Seksi no="3" judul="Analisis penyebab">
        <KV rows={[["Penyebab langsung (tindakan / kondisi tidak aman)", ""], ["Penyebab dasar (faktor pekerja / pekerjaan)", ""], ["Akar masalah", d?.akar_masalah]]} labelWidth="34%" />
      </Seksi>
      <Seksi no="4" judul="Tindakan perbaikan dan pencegahan (CAPA)">
        <Tabel kosong={d ? 0 : 5} rows={capa} kolom={[{ label: "No. CAPA", w: "14%" }, { label: "Tindakan", w: "46%" }, { label: "PIC", w: "16%" }, { label: "Tenggat", w: "12%" }, { label: "Status", w: "10%" }]}
          render={(c) => [c.nomor, c.judul, c.pic_nama, tgl(c.tenggat), c.status_display]} />
      </Seksi>
      <Seksi no="5" judul="Tim investigasi">
        <Tabel kosong={4} rows={[]} kolom={[{ label: "Nama", w: "40%" }, { label: "Jabatan", w: "40%" }, { label: "Paraf", w: "16%" }]} render={() => []} />
      </Seksi>
      <Ttd items={[{ peran: "Ketua tim investigasi", nama: d?.diverifikasi_oleh_nama, jabatan: "", tanggal: "" },
        { peran: "Mengetahui", nama: prof.pimpinan, jabatan: prof.jabatan_pimpinan, tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function Drill({ d, prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.tanggal} />
      <Seksi no="1" judul="Data simulasi">
        <div className="doc-pilihan">{Object.entries(JENIS_DRILL).map(([k, l]) => <Kotak key={k} on={d?.jenis === k}>{l}</Kotak>)}</div>
        <KV cols={2} rows={[["Tanggal", tgl(d?.tanggal)], ["Lokasi", d?.lokasi], ["Koordinator", d?.koordinator_nama],
          ["Jumlah peserta", d?.jumlah_peserta], ["Pihak luar terlibat", d?.pihak_luar], ["", ""]]} />
      </Seksi>
      <Seksi no="2" judul="Skenario"><Teks n={3}>{d?.skenario}</Teks></Seksi>
      <Seksi no="3" judul="Catatan waktu">
        <KV cols={2} rows={[["Alarm dibunyikan", d?.jam_alarm?.slice(0, 5)], ["Semua di titik kumpul", d?.jam_berkumpul?.slice(0, 5)],
          ["Waktu evakuasi", d?.durasi_evakuasi_menit != null ? `${d.durasi_evakuasi_menit} menit` : ""], ["Target", d ? `${d.target_menit} menit` : ""]]} />
      </Seksi>
      <Seksi no="4" judul="Evaluasi">
        <div className="doc-pilihan">{Object.entries(HASIL_DRILL).map(([k, l]) => <Kotak key={k} on={d?.hasil === k}>{l}</Kotak>)}</div>
        <KV rows={[["Temuan / kendala", d?.temuan], ["Rekomendasi perbaikan", d?.rekomendasi]]} labelWidth="22%" />
      </Seksi>
      <Ttd items={[{ peran: "Koordinator simulasi", nama: d?.koordinator_nama, jabatan: "", tanggal: tgl(d?.tanggal) },
        { peran: "Mengetahui", nama: prof.pimpinan, jabatan: prof.jabatan_pimpinan, tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function Mcu({ list, prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} tanggal={new Date()} />
      <Tabel kecil rows={list || []} kosong={list ? 0 : 15}
        kolom={[{ label: "Nama pekerja", w: "20%" }, { label: "Bagian", w: "12%" }, { label: "Jenis pemeriksaan", w: "12%" }, { label: "Tanggal", w: "11%" }, { label: "Pemeriksa", w: "14%" }, { label: "Kesimpulan kelaikan", w: "13%" }, { label: "Rekomendasi kerja", w: "18%" }, { label: "Berikutnya", w: "10%" }]}
        render={(r) => [r.pekerja_nama, r.departemen, JENIS_MCU[r.jenis], tgl(r.tanggal), r.pemeriksa, KELAIKAN[r.kelaikan], r.rekomendasi, tgl(r.berlaku_sampai)]} />
      <Catatan>Rekapitulasi ini hanya memuat kesimpulan kelaikan kerja. Hasil pemeriksaan medis lengkap bersifat rahasia dan disimpan terpisah oleh dokter pemeriksa / tim HSE.</Catatan>
      <Ttd items={[{ peran: "Dibuat oleh", nama: prof.ahli_k3, jabatan: "HSE", tanggal: tgl(new Date()) }, { peran: "Dokter pemeriksa", nama: "", jabatan: "", tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

function LingkunganKerja({ list, prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} tanggal={new Date()} />
      <Tabel kecil rows={list || []} kosong={list ? 0 : 12}
        kolom={[{ label: "Tanggal", w: "9%" }, { label: "Lokasi", w: "13%" }, { label: "Faktor", w: "9%" }, { label: "Parameter", w: "15%" }, { label: "Hasil", w: "9%", c: 1 }, { label: "NAB / standar", w: "10%", c: 1 }, { label: "Keterangan", w: "9%", c: 1 }, { label: "Pelaksana / no. laporan", w: "13%" }, { label: "Tindak lanjut", w: "13%" }]}
        render={(r) => [tgl(r.tanggal), r.lokasi, FAKTOR_LK[r.faktor], r.parameter, `${angka(r.nilai, 1)} ${r.satuan}`, `${r.arah === "MIN" ? "≥" : "≤"} ${angka(r.nab, 1)} ${r.satuan}`, r.memenuhi ? "Memenuhi" : "Tidak memenuhi", [r.pelaksana, r.no_laporan].filter(Boolean).join(" / "), r.tindak_lanjut]} />
      <Ttd items={[{ peran: "Dibuat oleh", nama: prof.ahli_k3, jabatan: "Ahli K3", tanggal: tgl(new Date()) }, { peran: "Mengetahui", nama: prof.pimpinan, jabatan: prof.jabatan_pimpinan, tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function Limbah({ list, extra, prof, meta }) {
  const { dari, sampai, neraca = [] } = extra || {};
  return (
    <>
      <Kop prof={prof} meta={meta} tanggal={sampai} />
      <p className="doc-periode">Periode: {tgl(dari)} sampai {tgl(sampai)}</p>
      <Seksi no="A" judul="Logbook limbah B3 masuk dan keluar TPS">
        <Tabel kecil rows={list || []} kosong={list?.length ? 0 : 12}
          kolom={[{ label: "Tanggal", w: "9%" }, { label: "Kode", w: "6%" }, { label: "Jenis limbah", w: "15%" }, { label: "Sumber", w: "13%" }, { label: "Masuk", w: "7%", c: 1 }, { label: "Keluar", w: "7%", c: 1 }, { label: "Satuan", w: "5%", c: 1 }, { label: "Kemasan", w: "9%" }, { label: "Pengangkut / pengolah", w: "15%" }, { label: "No. manifest", w: "10%" }]}
          render={(r) => [tgl(r.tanggal), r.jenis_kode, r.jenis_nama, r.sumber, r.arah === "MASUK" ? angka(r.jumlah, 1) : "", r.arah === "KELUAR" ? angka(r.jumlah, 1) : "", r.satuan, r.kemasan, r.tujuan, r.no_manifest]} />
      </Seksi>
      <Seksi no="B" judul="Neraca limbah B3 (sampai akhir periode)">
        <Tabel kecil rows={neraca} kosong={neraca.length ? 0 : 5}
          kolom={[{ label: "Kode", w: "8%" }, { label: "Jenis limbah", w: "24%" }, { label: "Total masuk", w: "11%", c: 1 }, { label: "Total keluar", w: "11%", c: 1 }, { label: "Sisa di TPS", w: "11%", c: 1 }, { label: "Masuk tertua", w: "11%" }, { label: "Batas simpan", w: "11%" }, { label: "Status", w: "10%" }]}
          render={(r) => [r.kode, r.nama, `${angka(r.masuk, 1)} ${r.satuan}`, `${angka(r.keluar, 1)} ${r.satuan}`, `${angka(r.sisa, 1)} ${r.satuan}`, tgl(r.masuk_tertua), tgl(r.batas_simpan), STATUS_LIMBAH[r.status]]} />
      </Seksi>
      <Catatan>Limbah B3 disimpan di TPS berizin dengan kemasan berlabel dan bersimbol sesuai karakteristiknya, lalu diserahkan kepada pengangkut / pengolah yang memiliki perizinan dengan manifest (festronik). Lama penyimpanan mengikuti ketentuan PP 22/2021 dan persetujuan lingkungan perusahaan.</Catatan>
      <Ttd items={[{ peran: "Petugas TPS limbah B3", nama: "", jabatan: "", tanggal: tgl(sampai) }, { peran: "Mengetahui", nama: prof.pimpinan, jabatan: prof.jabatan_pimpinan, tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function Toolbox({ d, prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.waktu} />
      <KV cols={2} rows={[["Topik", d?.topik], ["Lokasi", d?.lokasi], ["Hari, tanggal", d ? new Date(d.waktu).toLocaleDateString("id-ID", { weekday: "long", day: "numeric", month: "long", year: "numeric" }) : ""],
        ["Jam / durasi", d ? `${jam(d.waktu)}, ${d.durasi_menit} menit` : ""], ["Dipimpin oleh", d?.pemimpin_nama], ["Jumlah peserta", d?.jumlah_peserta]]} />
      <KV rows={[["Materi / pesan keselamatan", d?.materi], ["Bahaya pekerjaan hari ini", d?.bahaya_hari_ini]]} labelWidth="24%" />
      <Tabel rows={d?.peserta || []} kosong={d ? Math.max(0, 5 - (d.peserta?.length || 0)) + (d.peserta?.length || 0) : 20}
        kolom={[{ label: "Nama", w: "34%" }, { label: "Bagian / perusahaan", w: "30%" }, { label: "Keterangan", w: "16%" }, { label: "Paraf", w: "14%" }]}
        render={(p) => [p.nama_tampil, p.departemen || p.perusahaan, p.cara === "HP" ? "Konfirmasi HP" : "", ""]} />
      <Ttd items={[{ peran: "Pemimpin toolbox meeting", nama: d?.pemimpin_nama, jabatan: "", tanggal: tgl(d?.waktu) }]} />
      <Dasar meta={meta} />
    </>
  );
}

function Pelatihan({ d, prof, meta }) {
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.tanggal} />
      <KV cols={2} rows={[["Jenis", JENIS_PELATIHAN[d?.jenis]], ["Judul", d?.judul], ["Tanggal", tgl(d?.tanggal)], ["Durasi", d ? `${angka(d.durasi_jam, 1)} jam` : ""],
        ["Instruktur", d?.instruktur], ["Lembaga / PJK3", d?.lembaga], ["Lokasi", d?.lokasi], ["Nilai lulus", d?.nilai_lulus]]} />
      <KV rows={[["Pokok materi", d?.materi]]} labelWidth="18%" />
      <Tabel rows={d?.peserta || []} kosong={d ? 0 : 20}
        kolom={[{ label: "Nama peserta", w: "26%" }, { label: "Bagian / perusahaan", w: "22%" }, { label: "Hadir", w: "7%", c: 1 }, { label: "Pre test", w: "9%", c: 1 }, { label: "Post test", w: "9%", c: 1 }, { label: "Lulus", w: "8%", c: 1 }, { label: "Paraf", w: "12%" }]}
        render={(p) => [p.nama_tampil, p.departemen || p.perusahaan, p.hadir ? "✓" : "", angka(p.nilai_pre), angka(p.nilai_post), p.lulus == null ? "" : p.lulus ? "Ya" : "Tidak", ""]} />
      <Ttd items={[{ peran: "Instruktur", nama: d?.instruktur, jabatan: "", tanggal: tgl(d?.tanggal) }, { peran: "Mengetahui", nama: prof.ahli_k3, jabatan: "Ahli K3 / HSE", tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function NotulenP2k3({ d, prof, meta, extra }) {
  const users = extra?.users || {};
  return (
    <>
      <Kop prof={prof} meta={meta} nomor={d?.nomor} tanggal={d?.tanggal} />
      <KV cols={2} rows={[["Hari, tanggal", d ? new Date(d.tanggal).toLocaleDateString("id-ID", { weekday: "long", day: "numeric", month: "long", year: "numeric" }) : ""], ["Jam", jam(d?.tanggal)],
        ["Tempat", d?.tempat], ["Pimpinan rapat", d?.pimpinan_rapat], ["Notulis", d?.notulis], ["No. pengesahan P2K3", prof.no_sk_p2k3]]} />
      <Seksi no="1" judul="Agenda"><Teks n={3}>{d?.agenda}</Teks></Seksi>
      <Seksi no="2" judul="Pembahasan"><Teks n={8}>{d?.pembahasan}</Teks></Seksi>
      <Seksi no="3" judul="Keputusan dan tindak lanjut">
        <Tabel rows={d?.keputusan || []} kosong={d ? 0 : 5} kolom={[{ label: "Uraian", w: "52%" }, { label: "PIC", w: "18%" }, { label: "Tenggat", w: "14%" }, { label: "No. CAPA", w: "12%" }]}
          render={(k) => [k.uraian, users[k.pic] || "", tgl(k.tenggat), k.capa_nomor || ""]} />
      </Seksi>
      <Seksi no="4" judul="Daftar hadir">
        <Tabel rows={d?.peserta || []} kosong={d ? 0 : 12} kolom={[{ label: "Nama", w: "34%" }, { label: "Jabatan", w: "30%" }, { label: "Unsur", w: "16%" }, { label: "Paraf", w: "14%" }]}
          render={(p) => [p.nama, p.jabatan, UNSUR_P2K3[p.unsur] || "", ""]} />
      </Seksi>
      <Ttd items={[{ peran: "Notulis", nama: d?.notulis, jabatan: "", tanggal: tgl(d?.tanggal) }, { peran: "Pimpinan rapat", nama: d?.pimpinan_rapat, jabatan: "", tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function LaporanP2k3({ d, prof, meta, extra }) {
  if (!d) return null;
  const p = d.perusahaan, k3 = d.data_k3, kg = d.kegiatan;
  const { kendala = "", saran = "" } = extra || {};
  const totalJamOrang = kg.pelatihan.reduce((s, t) => s + t.jam_orang, 0);
  return (
    <>
      <div className="doc-surat">
        <div>Nomor: ............................</div>
        <div>Perihal: Laporan Pelaksanaan Kegiatan P2K3 Semester {d.periode.semester} Tahun {d.periode.tahun}</div>
        <div style={{ marginTop: 10 }}>Kepada Yth.<br />{p.disnaker_tujuan || "Kepala Dinas Tenaga Kerja Provinsi"}<br />di tempat</div>
        <div style={{ marginTop: 6 }}>Tembusan: 1. Menteri Ketenagakerjaan; 2. Pimpinan {p.nama}</div>
      </div>
      <Kop prof={prof} meta={meta} tanggal={d.periode.akhir} nomor={`Semester ${d.periode.semester} / ${d.periode.tahun}`} />
      <p className="doc-periode">Periode laporan: {tgl(d.periode.awal)} sampai {tgl(d.periode.akhir)}</p>

      <Seksi no="A" judul="Data umum perusahaan">
        <KV rows={[["Nama perusahaan", p.nama], ["Nomor Induk Berusaha (NIB)", p.nib], ["Bidang usaha / KBLI", p.kbli], ["Alamat", p.alamat],
          ["Telepon / email", [p.telepon, p.email].filter(Boolean).join(" / ")],
          ["Jumlah tenaga kerja", `${angka(p.tk_l)} laki-laki, ${angka(p.tk_p)} perempuan, total ${angka(p.tk_total)} orang`],
          ["No. kepesertaan BPJS Ketenagakerjaan", p.bpjs], ["No. & tanggal pengesahan P2K3", [p.no_sk_p2k3, tgl(p.tanggal_sk_p2k3)].filter(Boolean).join(", ")]]} labelWidth="36%" />
        <Tabel kecil rows={p.anggota_p2k3 || []} kosong={p.anggota_p2k3?.length ? 0 : 6} kolom={[{ label: "Nama anggota P2K3", w: "30%" }, { label: "Jabatan di perusahaan", w: "30%" }, { label: "Kedudukan", w: "16%" }, { label: "Unsur", w: "20%" }]}
          render={(a) => [a.nama, a.jabatan, POSISI_P2K3[a.posisi] || a.posisi, UNSUR_P2K3[a.unsur] || a.unsur]} />
      </Seksi>

      <Seksi no="B" judul="Data K3">
        <h4>B.1 Personil K3 bersertifikat</h4>
        <Tabel kecil rows={k3.sertifikat_aktif} kosong={k3.sertifikat_aktif.length ? 0 : 3} kolom={[{ label: "Sertifikat / lisensi", w: "36%" }, { label: "Nama", w: "26%" }, { label: "Nomor", w: "20%" }, { label: "Berlaku sampai", w: "14%" }]}
          render={(s) => [s.nama, s.pemilik, s.nomor, s.berlaku_sampai ? tgl(s.berlaku_sampai) : "Tanpa masa berlaku"]} />
        <h4>B.2 Peralatan & sarana K3 yang wajib diperiksa / diuji</h4>
        <Tabel kecil rows={k3.izin_peralatan} kosong={k3.izin_peralatan.length ? 0 : 3} kolom={[{ label: "Kode", w: "16%" }, { label: "Peralatan / izin", w: "50%" }, { label: "Berlaku / tinjau s.d.", w: "16%" }, { label: "Status", w: "14%" }]}
          render={(x) => [x.kode, x.judul, tgl(x.tanggal_tinjau), STATUS_DOK_SMK3[x.status]]} />
        <h4>B.3 Kecelakaan kerja dan penyakit akibat kerja</h4>
        <Tabel kecil nomor={false} rows={[k3.kecelakaan_per_kategori]}
          kolom={[{ label: "Near miss", c: 1 }, { label: "P3K", c: 1 }, { label: "Medis", c: 1 }, { label: "LTI", c: 1 }, { label: "Fatal", c: 1 }, { label: "Kebakaran", c: 1 }, { label: "Kerusakan aset", c: 1 }, { label: "Lingkungan", c: 1 }]}
          render={(x) => [x.NEAR_MISS, x.FIRST_AID, x.MEDICAL, x.LTI, x.FATALITY, x.FIRE, x.PROPERTY_DAMAGE, x.ENVIRONMENT]} />
        <KV cols={2} rows={[["Jam kerja orang", angka(k3.jam_kerja)], ["Hari kerja hilang", angka(k3.hari_hilang)],
          ["Frequency rate (LTIFR)", k3.ltifr == null ? "-" : angka(k3.ltifr, 2)], ["Severity rate", k3.severity_rate == null ? "-" : angka(k3.severity_rate, 2)],
          ["Penyakit akibat kerja", "............"], ["Laporan bahaya / kondisi tidak aman", angka((k3.kecelakaan_per_kategori.UNSAFE_ACT || 0) + (k3.kecelakaan_per_kategori.UNSAFE_CONDITION || 0))]]} />
      </Seksi>

      <Seksi no="C" judul="Kegiatan K3">
        <KV rows={[
          ["1. Rapat P2K3", kg.rapat_p2k3.length ? `${kg.rapat_p2k3.length} kali (${kg.rapat_p2k3.map((r) => tgl(r.tanggal)).join("; ")})` : "Belum ada"],
          ["2. Kebijakan K3", kg.kebijakan_k3 ? "Ada, ditetapkan dan dikomunikasikan" : "Belum ada"],
          ["3. Rencana / program kerja K3", kg.rencana_k3.length ? kg.rencana_k3.map((r) => `${r.kode} ${r.judul}`).join("; ") : "Belum ada"],
          ["4. Pemeriksaan / inspeksi tempat kerja", `${kg.inspeksi.jumlah} kali, skor rata-rata ${angka(kg.inspeksi.rata_skor, 1)}%`],
          ["5. Pengukuran lingkungan kerja", `${kg.pengukuran_lingkungan.jumlah} parameter, ${kg.pengukuran_lingkungan.tidak_memenuhi} tidak memenuhi NAB`],
          ["6. Pelatihan & pembinaan K3", `${kg.pelatihan.length} kegiatan, ${angka(totalJamOrang, 1)} jam-orang; toolbox meeting ${kg.toolbox.jumlah} kali (${kg.toolbox.peserta} kehadiran)`],
          ["7. Identifikasi bahaya & pengendalian risiko", `${kg.hiradc.dokumen} dokumen HIRADC disetujui, ${kg.hiradc.jsa} JSA pada periode ini`],
          ["8. Pelayanan kesehatan kerja", `Pemeriksaan kesehatan: ${Object.values(kg.mcu).reduce((a, b) => a + b, 0)} orang (laik ${kg.mcu.FIT}, laik dengan catatan ${kg.mcu.FIT_CATATAN}, tidak laik sementara ${kg.mcu.UNFIT_SEMENTARA}, tidak laik ${kg.mcu.UNFIT})`],
          ["9. Simulasi tanggap darurat", kg.drill.length ? kg.drill.map((x) => `${x.jenis} ${tgl(x.tanggal)} (${x.peserta} peserta, ${x.hasil})`).join("; ") : "Belum ada"],
          ["10. Tindakan perbaikan (CAPA)", `${kg.capa.dibuat} dibuat, ${kg.capa.selesai} selesai diverifikasi`],
          ["11. Penyediaan APD", `${angka(kg.apd_diserahkan)} unit diserahkan`],
          ["12. Pengelolaan limbah B3", kg.limbah_b3.filter((x) => x.masuk || x.keluar).map((x) => `${x.kode} sisa ${angka(x.sisa, 1)} ${x.satuan}`).join("; ") || "-"],
        ]} labelWidth="34%" />
        {kg.pelatihan.length > 0 && (
          <Tabel kecil rows={kg.pelatihan} kolom={[{ label: "Tanggal", w: "14%" }, { label: "Pelatihan", w: "42%" }, { label: "Jenis", w: "22%" }, { label: "Peserta", w: "8%", c: 1 }, { label: "Jam-orang", w: "10%", c: 1 }]}
            render={(t) => [tgl(t.tanggal), t.judul, t.jenis, t.peserta, angka(t.jam_orang, 1)]} />
        )}
      </Seksi>
      <Seksi no="D" judul="Hambatan / kendala"><Teks n={3}>{kendala}</Teks></Seksi>
      <Seksi no="E" judul="Saran / rekomendasi"><Teks n={3}>{saran}</Teks></Seksi>
      <Ttd items={[{ peran: "Ketua P2K3", nama: (p.anggota_p2k3 || []).find((a) => a.posisi === "KETUA")?.nama || p.pimpinan, jabatan: "", tanggal: tgl(new Date()) },
        { peran: "Sekretaris P2K3", nama: (p.anggota_p2k3 || []).find((a) => a.posisi === "SEKRETARIS")?.nama || p.ahli_k3, jabatan: "Ahli K3", tanggal: "" }]} />
      <Catatan>Laporan disampaikan ketua P2K3 kepada kepala dinas provinsi yang membidangi ketenagakerjaan dengan tembusan kepada Menteri setiap 6 bulan atau sewaktu-waktu bila diperlukan, secara elektronik melalui sistem informasi Kementerian Ketenagakerjaan (atau manual bila sistem belum tersedia). Periksa kembali format lampiran resmi sebelum dikirim.</Catatan>
      <Dasar meta={meta} />
    </>
  );
}

// ---------------------------------------------------------------------------
function DaftarInduk({ list, prof, meta, extra }) {
  return (
    <>
      <Kop prof={prof} meta={meta} tanggal={new Date()} />
      {list && extra?.cakupan && (
        <p className="doc-cakupan">Cakupan: {extra.cakupan}{extra.elemen ? ` · Elemen ${extra.elemen}` : ""} · {list.length} dokumen</p>
      )}
      <Tabel kecil rows={list || []} kosong={list?.length ? 0 : 15}
        kolom={[{ label: "Kode", w: "9%" }, { label: "Judul dokumen", w: "21%" }, { label: "Jenis", w: "8%" }, { label: "Elemen SMK3", w: "15%" }, { label: "Rev.", w: "4%", c: 1 }, { label: "Berlaku", w: "8%" }, { label: "Tinjau s.d.", w: "8%" }, { label: "Pemilik", w: "7%" }, { label: "Distribusi / lokasi", w: "12%" }, { label: "Status", w: "7%" }]}
        render={(r) => [r.kode, r.judul, JENIS_DOK[r.jenis], ELEMEN_SMK3[r.elemen], r.revisi, tgl(r.tanggal_berlaku), tgl(r.tanggal_tinjau), r.pemilik, r.distribusi, STATUS_DOK_SMK3[r.status]]} />
      <Ttd items={[{ peran: "Pengendali dokumen", nama: prof.ahli_k3, jabatan: "", tanggal: tgl(new Date()) }, { peran: "Disetujui", nama: prof.pimpinan, jabatan: prof.jabatan_pimpinan, tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

function RiwayatDokumen({ d, prof, meta }) {
  const riwayat = d?.riwayat ? [...d.riwayat].reverse() : [];  // urut terlama -> terbaru
  return (
    <>
      <Kop prof={prof} meta={{ ...meta, revisi: d ? String(d.revisi).padStart(2, "0") : undefined }} nomor={d?.kode} tanggal={new Date()} />
      <Seksi no="1" judul="Identitas dokumen">
        <KV cols={2} rows={[
          ["Kode", d?.kode], ["Judul", d?.judul],
          ["Jenis", d ? JENIS_DOK[d.jenis] : ""], ["Elemen SMK3", d ? ELEMEN_SMK3[d.elemen] : ""],
          ["Revisi saat ini", d?.revisi], ["Status", d ? STATUS_DOK_SMK3[d.status] : ""],
          ["Tanggal berlaku", tgl(d?.tanggal_berlaku)], ["Tinjau / perpanjang s.d.", tgl(d?.tanggal_tinjau)],
          ["Pemilik / bagian", d?.pemilik], ["Dasar hukum", d?.dasar_hukum],
        ]} />
        <KV rows={[["Distribusi / lokasi salinan terkendali", d?.distribusi]]} labelWidth="28%" />
      </Seksi>
      <Seksi no="2" judul="Riwayat perubahan">
        <Tabel kecil rows={riwayat} kosong={riwayat.length ? 0 : 10}
          kolom={[{ label: "Tanggal dicatat", w: "11%" }, { label: "Rev.", w: "5%", c: 1 }, { label: "Jenis perubahan", w: "13%" }, { label: "Ringkasan perubahan / alasan", w: "35%" }, { label: "Berlaku", w: "9%" }, { label: "Tinjau s.d.", w: "9%" }, { label: "Dicatat oleh", w: "11%" }, { label: "File", w: "5%", c: 1 }]}
          render={(r) => [tgl(r.created_at), r.revisi, JENIS_RIWAYAT_DOK[r.jenis] || r.jenis, r.ringkasan, tgl(r.tanggal_berlaku), tgl(r.tanggal_tinjau), r.oleh_nama, r.file ? "Ada" : "-"]} />
      </Seksi>
      <Catatan>File setiap versi tersimpan di aplikasi (menu Dokumen SMK3). Salinan cetak yang sudah tidak berlaku ditarik dari lokasi distribusi dan diberi tanda "TIDAK BERLAKU".</Catatan>
      <Ttd items={[{ peran: "Pengendali dokumen", nama: prof.ahli_k3, jabatan: "", tanggal: tgl(new Date()) }, { peran: "Disetujui", nama: prof.pimpinan, jabatan: prof.jabatan_pimpinan, tanggal: "" }]} />
      <Dasar meta={meta} />
    </>
  );
}

export const DOCS = {
  kebijakan: Kebijakan, hiradc: Hiradc, jsa: Jsa, ptw: Ptw, inspeksi: Inspeksi, "kartu-apar": KartuApar, apd: Apd,
  "laporan-kecelakaan": LaporanKecelakaan, investigasi: Investigasi, drill: Drill, mcu: Mcu,
  "lingkungan-kerja": LingkunganKerja, limbah: Limbah, toolbox: Toolbox, pelatihan: Pelatihan,
  "notulen-p2k3": NotulenP2k3, "laporan-p2k3": LaporanP2k3, "daftar-induk": DaftarInduk,
  loto: Loto,
  "riwayat-dokumen": RiwayatDokumen,
};

