"use client";

import type { DatasetStatus } from "@/types";
import { useI18n } from "@/lib/i18n";
import type { TranslationKey } from "@/lib/i18n-strings";

const STATUS_CONFIG: Record<DatasetStatus, { className: string; dot?: string }> = {
  pending: { className: "bg-muted text-text-secondary" },
  // Status aktif: titik berdenyut sebagai micro-interaction (planning Fase 5).
  processing: {
    className: "bg-primary-soft text-primary",
    dot: "animate-pulse bg-primary",
  },
  done: { className: "bg-primary-soft text-primary" },
  // Error teknis (gagal proses) pakai merah tanah terbatas — design.md §2.
  failed: { className: "bg-danger-soft text-danger" },
};

/** design.md §7: status selalu disertai teks, bukan warna saja.
 * Label mengikuti bahasa aktif melalui kunci `status.*`. */
export function StatusBadge({ status }: { status: DatasetStatus }) {
  const { t } = useI18n();
  const config = STATUS_CONFIG[status];
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium ${config.className}`}
    >
      {config.dot && <span className={`h-1.5 w-1.5 rounded-full ${config.dot}`} aria-hidden />}
      {t(`status.${status}` as TranslationKey)}
    </span>
  );
}
