import { Route, Routes } from "react-router-dom";

import MainLayout from "./layouts/MainLayout.jsx";
import AlertsPage from "./pages/AlertsPage.jsx";
import CopilotPage from "./pages/CopilotPage.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import HeatmapPage from "./pages/HeatmapPage.jsx";
import IncidentsPage from "./pages/IncidentsPage.jsx";
import SensorsPage from "./pages/SensorsPage.jsx";

/**
 * Root application component. Defines all top-level routes, each rendered
 * inside the shared `MainLayout` (sidebar + navbar shell).
 */
function App() {
  return (
    <Routes>
      <Route path="/" element={<MainLayout />}>
        <Route index element={<DashboardPage />} />
        <Route path="sensors" element={<SensorsPage />} />
        <Route path="heatmap" element={<HeatmapPage />} />
        <Route path="alerts" element={<AlertsPage />} />
        <Route path="incidents" element={<IncidentsPage />} />
        <Route path="copilot" element={<CopilotPage />} />
      </Route>
    </Routes>
  );
}

export default App;
