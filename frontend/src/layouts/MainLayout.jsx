import { useEffect } from "react";
import { Outlet } from "react-router-dom";

import Navbar from "../components/layout/Navbar.jsx";
import Sidebar from "../components/layout/Sidebar.jsx";
import useLiveSocket from "../hooks/useLiveSocket.js";
import useLiveSync from "../hooks/useLiveSync.js";
import useAppStore from "../store/appStore.js";

/**
 * Shared application shell: fixed sidebar + top navbar, with the active
 * route rendered in the scrollable content area via `Outlet`.
 *
 * Also initializes the single shared WebSocket connection, wires it into
 * the domain store, and kicks off the initial REST load — all once,
 * regardless of which page is active.
 */
function MainLayout() {
  useLiveSocket();
  useLiveSync();

  const loadAll = useAppStore((state) => state.loadAll);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-sentinel-bg text-sentinel-text">
      <Sidebar />
      <div className="flex flex-1 flex-col overflow-hidden">
        <Navbar />
        <main className="flex-1 overflow-y-auto p-4 md:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default MainLayout;
