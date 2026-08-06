/**
 * Progress bar horizontal — design.md §5. Warna `--green-primary`, mendukung
 * mode determinate (persen diketahui) dan indeterminate (bar berjalan) dengan
 * label tahap opsional ("Mengonversi...", "Mendeteksi suara...", dst).
 */
interface ProgressBarProps {
  /** 0–100; jika null/undefined, tampilkan animasi indeterminate. */
  value?: number | null;
  label?: string;
}

export function ProgressBar({ value, label }: ProgressBarProps) {
  const indeterminate = value === null || value === undefined;
  const width = indeterminate ? 0 : Math.min(100, Math.max(0, value));

  return (
    <div aria-live="polite">
      {label && (
        <p className="mb-1.5 flex items-center gap-2 text-sm text-text-secondary">
          <span className="h-2 w-2 animate-pulse rounded-full bg-primary" />
          <span>{label}</span>
          {!indeterminate && (
            <span className="ml-auto tabular-nums text-text-primary">{Math.round(width)}%</span>
          )}
        </p>
      )}
      <div className="relative h-2 overflow-hidden rounded-full bg-muted">
        {indeterminate ? (
          <span className="absolute top-0 h-full w-2/5 animate-progress-slide rounded-full bg-primary" />
        ) : (
          <span
            className="block h-full rounded-full bg-primary transition-[width] duration-300 ease-out"
            style={{ width: `${width}%` }}
          />
        )}
      </div>
    </div>
  );
}
