function ErrorState({ message = "Something went wrong.", onRetry }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-sentinel-danger/30 bg-sentinel-danger/5 p-12 text-center">
      <span className="text-2xl">⚠️</span>
      <p className="text-sm font-medium text-sentinel-text">Couldn't load this data</p>
      <p className="text-xs text-sentinel-muted">{message}</p>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-1 rounded-lg border border-sentinel-border px-3 py-1.5 text-xs font-medium text-sentinel-text transition-colors hover:border-sentinel-accent hover:text-sentinel-accent"
        >
          Retry
        </button>
      )}
    </div>
  );
}

export default ErrorState;
