function EmptyState({ icon = "📭", title, description }) {
  return (
    <div className="rounded-xl border border-sentinel-border bg-sentinel-panel p-10 text-center">
      <p className="text-3xl">{icon}</p>
      <p className="mt-3 text-sm font-medium text-sentinel-text">{title}</p>
      {description && <p className="mt-1 text-sm text-sentinel-muted">{description}</p>}
    </div>
  );
}

export default EmptyState;
