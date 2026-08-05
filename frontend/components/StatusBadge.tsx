import type { DatasetStatus } from "@/types";

const STATUS_CONFIG: Record<DatasetStatus, { label: string; className: string }> = {
  pending: { label: "Menunggu", className: "bg-muted text-text-secondary" },
  processing: { label: "Diproses", className: "bg-primary-soft text-primary" },
  done: { label: "Selesai", className: "bg-primary-soft text-primary" },
  failed: { label: "Gagal", className: "bg-muted text-text-secondary" },
};

/** design.md §7: status selalu disertai teks, bukan warna saja. */
export function StatusBadge({ status }: { status: DatasetStatus }) {
  const config = STATUS_CONFIG[status];
  return (
    <span className={`rounded-full px-3 py-1 text-xs font-medium ${config.className}`}>
      {config.label}
    </span>
  );
}
