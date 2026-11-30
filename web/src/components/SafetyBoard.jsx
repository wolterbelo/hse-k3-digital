import { fmtNum } from "../labels";

/** Papan "hari tanpa kecelakaan" seperti di gerbang pabrik. */
export default function SafetyBoard({ days, jamKerja, lti, tahun }) {
  const digits = days == null ? ["–", "–", "–"] : String(days).padStart(3, "0").split("");
  return (
    <section className="board" aria-label="Hari tanpa kecelakaan hilang hari kerja">
      <div className="board-title">Kami telah bekerja selama</div>
      <div className="board-digits">
        {digits.map((d, i) => (
          <span className="board-digit" key={i}>{d}</span>
        ))}
      </div>
      <div className="board-sub">hari tanpa kecelakaan hilang hari kerja (LTI)</div>
      <div className="board-foot">
        <div><b>{fmtNum(jamKerja)}</b><span>jam kerja tercatat {tahun}</span></div>
        <div><b>{lti}</b><span>LTI tahun ini</span></div>
      </div>
    </section>
  );
}
