import { useEffect, useRef, useState } from "react";
import { api } from "../api";
import { fmtDateTime } from "../labels";

export default function NotificationBell() {
  const [open, setOpen] = useState(false);
  const [unread, setUnread] = useState(0);
  const [items, setItems] = useState([]);
  const ref = useRef(null);

  const loadCount = () => api("/notifications/unread_count/").then((d) => setUnread(d.unread)).catch(() => {});

  useEffect(() => {
    loadCount();
    const t = setInterval(loadCount, 20000);
    const close = (e) => ref.current && !ref.current.contains(e.target) && setOpen(false);
    document.addEventListener("mousedown", close);
    return () => { clearInterval(t); document.removeEventListener("mousedown", close); };
  }, []);

  async function toggle() {
    if (!open) {
      const d = await api("/notifications/", { params: { page_size: 20 } });
      setItems(d.results);
    }
    setOpen(!open);
  }

  async function markAll() {
    await api("/notifications/mark_all_read/", { method: "POST" });
    setItems(items.map((i) => ({ ...i, dibaca: true })));
    setUnread(0);
  }

  return (
    <div className="bell" ref={ref}>
      <button className="btn btn-sm" onClick={toggle} aria-expanded={open}>
        Notifikasi
        {unread > 0 && <span className="dot">{unread}</span>}
      </button>
      {open && (
        <div className="notif-pop">
          <div className="panel-head" style={{ padding: "10px 14px" }}>
            <h3>Notifikasi</h3>
            <button className="btn btn-ghost btn-sm" onClick={markAll}>Tandai semua dibaca</button>
          </div>
          {items.length === 0 && <div className="empty">Belum ada notifikasi.</div>}
          {items.map((n) => (
            <div key={n.id} className={`n ${n.dibaca ? "" : "unread"}`}>
              <b style={{ color: n.prioritas === "DARURAT" ? "var(--merah)" : undefined }}>{n.judul}</b>
              <p>{n.pesan}</p>
              <span className="muted small">{fmtDateTime(n.created_at)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
