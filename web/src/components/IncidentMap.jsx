import { useEffect, useRef } from "react";
import L from "leaflet";

const COLOR = { RENDAH: "#5f6b6d", SEDANG: "#1f5f8b", TINGGI: "#a85a00", KRITIS: "#c62828" };

/** Peta titik GPS laporan (OpenStreetMap, gratis tanpa API key). */
export default function IncidentMap({ points, height = 340, onSelect }) {
  const el = useRef(null);
  const map = useRef(null);
  const layer = useRef(null);

  useEffect(() => {
    map.current = L.map(el.current, { scrollWheelZoom: false }).setView([-6.285, 107.17], 15);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: "&copy; OpenStreetMap",
    }).addTo(map.current);
    layer.current = L.layerGroup().addTo(map.current);
    return () => map.current.remove();
  }, []);

  useEffect(() => {
    layer.current.clearLayers();
    const valid = points.filter((p) => p.latitude && p.longitude);
    valid.forEach((p) => {
      const m = L.circleMarker([+p.latitude, +p.longitude], {
        radius: 8, color: "#fff", weight: 2, fillColor: COLOR[p.tingkat_keparahan] || "#1d2a2e", fillOpacity: 0.95,
      }).bindTooltip(`${p.nomor || ""} ${p.judul || ""}`);
      if (onSelect) m.on("click", () => onSelect(p));
      m.addTo(layer.current);
    });
    if (valid.length) map.current.fitBounds(valid.map((p) => [+p.latitude, +p.longitude]), { padding: [30, 30], maxZoom: 17 });
  }, [points, onSelect]);

  return <div ref={el} className="map" style={{ height }} />;
}
