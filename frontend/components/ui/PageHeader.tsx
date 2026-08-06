import type { ReactNode } from "react";

interface PageHeaderProps {
  title: string;
  description?: string;
  /** Konten tambahan di bawah deskripsi (badge, tombol, dsb). */
  children?: ReactNode;
  /** Tampilkan pola geometris tipis di sudut card (design.md §4). */
  pattern?: boolean;
}

/**
 * Header halaman dengan sudut atas melengkung menyerupai siluet mihrab
 * (design.md §4). Dipakai konsisten di semua halaman utama.
 */
export function PageHeader({ title, description, children, pattern = true }: PageHeaderProps) {
  return (
    <section className="relative overflow-hidden rounded-t-[3rem] rounded-b-2xl border border-border bg-surface p-8 shadow-card">
      {pattern && (
        <div
          className="pattern-geo pointer-events-none absolute -right-10 -top-10 h-48 w-48 opacity-[0.06]"
          aria-hidden
        />
      )}
      <div className="relative">
        <h1 className="text-3xl font-bold tracking-tight">{title}</h1>
        {description && (
          <p className="mt-2 max-w-prose text-text-secondary">{description}</p>
        )}
        {children && <div className="mt-5">{children}</div>}
      </div>
    </section>
  );
}
