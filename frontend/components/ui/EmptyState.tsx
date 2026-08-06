import type { ReactNode } from "react";

interface EmptyStateProps {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: ReactNode;
}

/**
 * Empty state — design.md §4: pola geometris tipis sebagai background dekoratif
 * (opacity rendah), ikon + judul + deskripsi + aksi opsional.
 */
export function EmptyState({ icon, title, description, action }: EmptyStateProps) {
  return (
    <div className="relative overflow-hidden rounded-2xl border border-dashed border-border bg-surface px-6 py-14 text-center">
      {/* Dekorasi pola geometris halus di belakang konten */}
      <div className="pattern-geo pointer-events-none absolute inset-0 opacity-[0.05]" aria-hidden />

      <div className="relative">
        {icon && (
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-primary-soft text-primary">
            {icon}
          </div>
        )}
        <h3 className="text-base font-semibold">{title}</h3>
        {description && (
          <p className="mx-auto mt-2 max-w-prose text-sm text-text-secondary">{description}</p>
        )}
        {action && <div className="mt-5 flex justify-center">{action}</div>}
      </div>
    </div>
  );
}
