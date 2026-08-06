import { IconSpinner } from "@/components/ui/Icons";

/** Spinner putar sederhana untuk aksi yang sedang berjalan. */
export function Spinner({ label, className = "" }: { label?: string; className?: string }) {
  return (
    <span
      role="status"
      aria-live="polite"
      className={`inline-flex items-center gap-2 text-sm text-text-secondary ${className}`}
    >
      <IconSpinner size={18} className="animate-spin text-primary" />
      {label && <span>{label}</span>}
    </span>
  );
}

/** Blok skeleton untuk meniru bentuk card/section saat memuat data. */
export function SkeletonBlock({ className = "" }: { className?: string }) {
  return <div className={`skeleton ${className}`} aria-hidden />;
}

/**
 * Beberapa baris skeleton untuk meniru tabel/list — dipakai saat loading
 * menggantikan isi tabel agar layout tidak "lompat".
 */
export function SkeletonRows({ rows = 4 }: { rows?: number }) {
  return (
    <div className="space-y-3 px-6 py-5" aria-hidden>
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="flex items-center gap-4">
          <SkeletonBlock className="h-4 w-1/3" />
          <SkeletonBlock className="h-4 w-1/5" />
          <SkeletonBlock className="ml-auto h-5 w-16 rounded-full" />
        </div>
      ))}
    </div>
  );
}
