import { NavLink } from "react-router-dom";

const NAV_ITEMS = [
  { to: "/", label: "Dashboard", icon: "📊", end: true },
  { to: "/sensors", label: "Sensors", icon: "📡", end: false },
  { to: "/heatmap", label: "Heatmap", icon: "🗺️", end: false },
  { to: "/alerts", label: "Alerts", icon: "🔔", end: false },
  { to: "/incidents", label: "Incidents", icon: "🚨", end: false },
  { to: "/copilot", label: "Copilot", icon: "🤖", end: false },
];

/**
 * Left navigation sidebar. Collapses to icon-only on small screens and
 * expands to icon + label on medium screens and up.
 */
function Sidebar() {
  return (
    <aside className="flex h-full w-16 flex-col border-r border-sentinel-border bg-sentinel-panel md:w-56">
      <div className="flex h-16 items-center justify-center border-b border-sentinel-border px-2 md:justify-start md:px-5">
        <span className="text-2xl">🛡️</span>
        <span className="ml-2 hidden text-lg font-semibold tracking-wide text-sentinel-text md:inline">
          SentinelAI
        </span>
      </div>

      <nav className="flex flex-1 flex-col gap-1 p-2 md:p-3">
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              [
                "flex items-center justify-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors md:justify-start",
                isActive
                  ? "bg-sentinel-accent/10 text-sentinel-accent"
                  : "text-sentinel-muted hover:bg-sentinel-border/50 hover:text-sentinel-text",
              ].join(" ")
            }
          >
            <span className="text-lg">{item.icon}</span>
            <span className="hidden md:inline">{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="hidden border-t border-sentinel-border p-4 text-xs text-sentinel-muted md:block">
        ET AI Hackathon 2026
      </div>
    </aside>
  );
}

export default Sidebar;
