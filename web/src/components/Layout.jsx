import { useEffect, useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import NotificationBell from "./NotificationBell";
import SOSBanner from "./SOSBanner";

export default function Layout() {
  const { user, canViewAll, logout } = useAuth();
  const [sosCount, setSosCount] = useState(0);
  const [menuOpen, setMenuOpen] = useState(false); // menu lipat di layar HP

  // cek alarm SOS aktif setiap 10 detik (untuk real-time bisa diganti WebSocket)
  const [sos, setSos] = useState([]);
  useEffect(() => {
    if (!canViewAll) return;
    let alive = true;
    const load = () => api("/sos/aktif/").then((d) => alive && (setSos(d), setSosCount(d.length))).catch(() => {});
    load();
    const t = setInterval(load, 10000);
    return () => { alive = false; clearInterval(t); };
  }, [canViewAll]);

  return (
    <div className="shell">
      <aside className={`side ${menuOpen ? "open" : ""}`}>
        <div className="brand">
          <div className="brand-mark" aria-hidden>+</div>
          <div>
            <b>HSE K3 Digital</b>
            <small>Keselamatan kerja</small>
          </div>
          <button className="btn btn-sm menu-toggle" aria-expanded={menuOpen} onClick={() => setMenuOpen(!menuOpen)}>
            {menuOpen ? "Tutup menu" : "Menu"}{!menuOpen && sosCount > 0 && <span className="count">{sosCount}</span>}
          </button>
        </div>
        <nav className="nav" onClick={(e) => e.target.closest("a") && setMenuOpen(false)}>
          {canViewAll && <NavLink to="/" end>Dasbor</NavLink>}
          <div className="nav-grup">Operasional</div>
          <NavLink to="/insiden">Laporan insiden</NavLink>
          <NavLink to="/ptw">Izin kerja (PTW)</NavLink>
          <NavLink to="/inspeksi">Inspeksi</NavLink>
          <NavLink to="/capa">Tindakan perbaikan</NavLink>
          <NavLink to="/toolbox">Toolbox meeting</NavLink>
          <div className="nav-grup">Risiko</div>
          <NavLink to="/hiradc">HIRADC</NavLink>
          <NavLink to="/jsa">JSA</NavLink>
          <div className="nav-grup">Darurat</div>
          <NavLink to="/sos">
            Darurat (SOS) {sosCount > 0 && <span className="count">{sosCount}</span>}
          </NavLink>
          <NavLink to="/drill">Simulasi darurat</NavLink>
          <div className="nav-grup">Kesehatan & lingkungan</div>
          <NavLink to="/kesehatan">MCU & lingkungan kerja</NavLink>
          <NavLink to="/apd">APD</NavLink>
          <NavLink to="/limbah">Limbah B3</NavLink>
          <div className="nav-grup">Kompetensi</div>
          <NavLink to="/pelatihan">Pelatihan & induction</NavLink>
          <NavLink to="/sertifikat">Sertifikat</NavLink>
          <div className="nav-grup">Sistem K3</div>
          {canViewAll && <NavLink to="/p2k3">Rapat P2K3</NavLink>}
          <NavLink to="/dokumen-smk3">Dokumen SMK3</NavLink>
          <NavLink to="/dokumen">Pustaka dokumen</NavLink>
        </nav>
        <div className="side-foot">
          <div style={{ color: "#fff", fontWeight: 600 }}>{user.nama}</div>
          <div>{user.role_display}</div>
          <button className="btn btn-sm" onClick={logout}>Keluar</button>
        </div>
      </aside>
      <div className="main">
        <SOSBanner alerts={sos} />
        <div className="topbar">
          <span className="muted small">
            {new Date().toLocaleDateString("id-ID", { weekday: "long", day: "numeric", month: "long", year: "numeric" })}
          </span>
          <div style={{ display: "flex", gap: 8 }}>
            <NotificationBell />
            <button className="btn btn-sm only-narrow" onClick={logout}>Keluar</button>
          </div>
        </div>
        <main className="content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
