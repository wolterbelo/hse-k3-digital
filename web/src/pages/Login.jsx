import { useState } from "react";
import { useAuth } from "../auth";
import { ErrorBox, Field } from "../components/ui";

export default function Login() {
  const { login } = useAuth();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(username, password);
    } catch (err) {
      setError(err.status === 401 ? new Error("Username atau password salah.") : err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login">
      <div className="login-art">
        <div className="brand" style={{ padding: 0 }}>
          <div className="brand-mark" aria-hidden>+</div>
          <div><b>HSE K3 Digital</b></div>
        </div>
        <div>
          <h1>Laporkan bahaya sebelum menjadi kecelakaan.</h1>
          <p>
            Laporan bahaya, izin kerja, inspeksi, tindakan perbaikan dan tombol darurat dalam satu sistem
            untuk pekerja lapangan, tim HSE, dan manajemen.
          </p>
        </div>
        <span />
      </div>
      <div className="login-form">
        <form onSubmit={submit}>
          <h2 style={{ marginBottom: 18 }}>Masuk</h2>
          <ErrorBox error={error} />
          <Field label="Username">
            <input value={username} onChange={(e) => setUsername(e.target.value)} autoFocus required />
          </Field>
          <Field label="Password">
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </Field>
          <button className="btn btn-primary" style={{ width: "100%", justifyContent: "center" }} disabled={busy}>
            {busy ? "Memeriksa..." : "Masuk"}
          </button>
          <div className="demo-accounts">
            Akun demo (setelah <code>seed_demo</code>): <code>hse</code>, <code>pengawas</code>, <code>manajer</code>,{" "}
            <code>pekerja1</code>, password <code>hse12345</code>
          </div>
        </form>
      </div>
    </div>
  );
}
