import useConnectionStore from "../../store/connectionStore.js";

function ConnectionBadge() {
  const isConnected = useConnectionStore((state) => state.isConnected);

  return (
    <div className="flex items-center gap-2 rounded-full border border-sentinel-border bg-sentinel-bg px-3 py-1.5">
      <span
        className={[
          "h-2 w-2 rounded-full",
          isConnected ? "bg-sentinel-safe animate-pulse" : "bg-sentinel-danger",
        ].join(" ")}
      />
      <span className="text-xs font-medium text-sentinel-muted">
        {isConnected ? "Live" : "Disconnected"}
      </span>
    </div>
  );
}

export default ConnectionBadge;
