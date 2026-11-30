import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth";
import Layout from "./components/Layout";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Incidents from "./pages/Incidents";
import IncidentDetail from "./pages/IncidentDetail";
import IncidentForm from "./pages/IncidentForm";
import PTW from "./pages/PTW";
import Inspections from "./pages/Inspections";
import InspectionForm from "./pages/InspectionForm";
import Capa from "./pages/Capa";
import SOS from "./pages/SOS";
import Cetak from "./pages/Cetak";
import { Hiradc, Jsa } from "./pages/k3/Risiko";
import { Pelatihan, Sertifikat, Toolbox } from "./pages/k3/Kompetensi";
import Kesehatan from "./pages/k3/Kesehatan";
import Limbah from "./pages/k3/Limbah";
import Apd from "./pages/k3/Apd";
import Drill from "./pages/k3/Drill";
import { DokumenSmk3, P2K3 } from "./pages/k3/Sistem";
import Pustaka from "./pages/k3/Pustaka";

export default function App() {
  const { user, canViewAll } = useAuth();
  if (!user) return <Login />;

  return (
    <Routes>
      {/* halaman cetak tanpa menu samping */}
      <Route path="cetak/:doc/:id" element={<Cetak />} />
      <Route element={<Layout />}>
        <Route index element={canViewAll ? <Dashboard /> : <Navigate to="/insiden" replace />} />
        <Route path="insiden" element={<Incidents />} />
        <Route path="insiden/baru" element={<IncidentForm />} />
        <Route path="insiden/:id" element={<IncidentDetail />} />
        <Route path="ptw" element={<PTW />} />
        <Route path="inspeksi" element={<Inspections />} />
        <Route path="inspeksi/baru" element={<InspectionForm />} />
        <Route path="capa" element={<Capa />} />
        <Route path="sos" element={<SOS />} />
        {/* modul tambahan K3 */}
        <Route path="hiradc" element={<Hiradc />} />
        <Route path="jsa" element={<Jsa />} />
        <Route path="toolbox" element={<Toolbox />} />
        <Route path="pelatihan" element={<Pelatihan />} />
        <Route path="sertifikat" element={<Sertifikat />} />
        <Route path="kesehatan" element={<Kesehatan />} />
        <Route path="limbah" element={<Limbah />} />
        <Route path="apd" element={<Apd />} />
        <Route path="drill" element={<Drill />} />
        <Route path="p2k3" element={canViewAll ? <P2K3 /> : <Navigate to="/" replace />} />
        <Route path="dokumen-smk3" element={<DokumenSmk3 />} />
        <Route path="dokumen" element={<Pustaka />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
