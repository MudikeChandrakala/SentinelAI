/**
 * The backend serializes timestamps via `datetime.utcnow()` without a
 * trailing "Z" or UTC offset. We treat any offset-less ISO string as UTC
 * so relative-time math is correct regardless of the viewer's timezone.
 */
function toDate(isoString) {
  if (!isoString) return null;
  const hasOffset = /Z$|[+-]\d{2}:\d{2}$/.test(isoString);
  return new Date(hasOffset ? isoString : `${isoString}Z`);
}

export function formatRelativeTime(isoString) {
  const date = toDate(isoString);
  if (!date || Number.isNaN(date.getTime())) return "—";

  const diffSec = Math.round((Date.now() - date.getTime()) / 1000);
  if (diffSec < 5) return "just now";
  if (diffSec < 60) return `${diffSec}s ago`;

  const diffMin = Math.round(diffSec / 60);
  if (diffMin < 60) return `${diffMin}m ago`;

  const diffHr = Math.round(diffMin / 60);
  if (diffHr < 24) return `${diffHr}h ago`;

  const diffDay = Math.round(diffHr / 24);
  return `${diffDay}d ago`;
}

export function formatDateTime(isoString) {
  const date = toDate(isoString);
  if (!date || Number.isNaN(date.getTime())) return "—";
  return date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}
