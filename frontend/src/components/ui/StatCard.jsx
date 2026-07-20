function StatCard({ label, value, unit, tone = "text-sentinel-text", icon }) {
  return (
    <div className="rounded-xl border border-sentinel-border bg-sentinel-panel p-5">
      <div className="flex items-center justify-between">
        <p className="text-xs font-medium uppercase tracking-wide text-sentinel-muted">{label}</p>
        {icon && <span className="text-lg opacity-70">{icon}</span>}
      </div>
      <p className={`mt-2 font-mono text-3xl font-bold ${tone}`}>
        {value}
        {unit && <span className="ml-1 text-base font-medium text-sentinel-muted">{unit}</span>}
      </p>
    </div>
  );
}

export default StatCard;
