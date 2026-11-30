import { TONE } from "../labels";

export function Badge({ value, label, tone }) {
  if (value == null || value === "") return <span className="muted">-</span>;
  return <span className={`badge badge-${tone || TONE[value] || "mute"}`}>{label || value}</span>;
}

export function ErrorBox({ error }) {
  if (!error) return null;
  return <div className="alert alert-error">{error.message || String(error)}</div>;
}

export function Field({ label, children, hint }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
      {hint && <small className="muted">{hint}</small>}
    </label>
  );
}
