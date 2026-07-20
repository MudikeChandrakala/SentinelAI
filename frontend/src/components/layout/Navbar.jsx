import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";

import { formatRelativeTime } from "../../lib/format.js";
import useAppStore from "../../store/appStore.js";
import ConnectionBadge from "../ui/ConnectionBadge.jsx";

const PAGE_META = {
  "/": { title: "Overview", subtitle: "Live plant-wide safety summary" },
  "/sensors": { title: "Sensors", subtitle: "Live readings across every zone" },
  "/heatmap": { title: "Risk Heatmap", subtitle: "Facility-wide spatial risk visualization" },
  "/alerts": { title: "Alerts", subtitle: "All safety alerts, newest first" },
  "/incidents": { title: "Incidents", subtitle: "Tracked safety incidents by zone" },
  "/copilot": { title: "Copilot", subtitle: "Ask about live plant safety conditions" },
};

/**
 * Top navigation bar. Shows page context, a live WebSocket connection
 * status indicator, and a self-updating "last tick" timestamp.
 */
function Navbar() {
  const location = useLocation();
  const meta = PAGE_META[location.pathname] || PAGE_META["/"];
  const lastTickAt = useAppStore((state) => state.lastTickAt);

  // Re-render once a second so the relative "updated Xs ago" label stays fresh.
  const [, forceTick] = useState(0);
  useEffect(() => {
    const interval = setInterval(() => forceTick((n) => n + 1), 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-sentinel-border bg-sentinel-panel px-4 md:px-6">
      <div>
        <h1 className="text-base font-semibold text-sentinel-text md:text-lg">{meta.title}</h1>
        <p className="hidden text-xs text-sentinel-muted md:block">{meta.subtitle}</p>
      </div>

      <div className="flex items-center gap-3">
        {lastTickAt && (
          <span className="hidden font-mono text-[11px] text-sentinel-muted sm:inline">
            updated {formatRelativeTime(lastTickAt)}
          </span>
        )}
        <ConnectionBadge />
        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-sentinel-accent/10 text-sm font-semibold text-sentinel-accent">
          OP
        </div>
      </div>
    </header>
  );
}

export default Navbar;
