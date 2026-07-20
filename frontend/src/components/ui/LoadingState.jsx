function LoadingState({ label = "Loading..." }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-sentinel-border bg-sentinel-panel p-12 text-center">
      <span className="h-8 w-8 animate-spin rounded-full border-2 border-sentinel-border border-t-sentinel-accent" />
      <p className="text-sm text-sentinel-muted">{label}</p>
    </div>
  );
}

export default LoadingState;
