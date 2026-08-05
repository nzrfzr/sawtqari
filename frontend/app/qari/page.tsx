import Link from "next/link";

import { listQari } from "@/lib/api";
import { CATEGORY_LABELS } from "@/lib/categories";
import { QariForm } from "@/components/QariForm";
import { QARI_CATEGORIES } from "@/types";

interface QariPageProps {
  searchParams: { search?: string; category?: string; page?: string };
}

/** Halaman daftar qari + form tambah (planning.md Fase 1). */
export default async function QariPage({ searchParams }: QariPageProps) {
  const search = searchParams.search ?? "";
  const category = searchParams.category ?? "";
  const page = Math.max(1, Number(searchParams.page ?? 1));

  let data;
  let fetchError: string | null = null;
  try {
    data = await listQari({ search: search || undefined, category: category || undefined, page });
  } catch {
    data = null;
    fetchError = "Backend tidak dapat dihubungi — pastikan API berjalan.";
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">Daftar Qari</h1>
        <QariForm />
      </div>

      {/* Filter pencarian & kategori — server-side via query params */}
      <form method="GET" action="/qari" className="flex flex-wrap gap-3">
        <input
          name="search"
          defaultValue={search}
          placeholder="Cari nama..."
          className="w-64 rounded-[10px] border border-border bg-surface px-3 py-2 text-sm focus:border-primary focus:outline-none"
        />
        <select
          name="category"
          defaultValue={category}
          className="rounded-[10px] border border-border bg-surface px-3 py-2 text-sm focus:border-primary focus:outline-none"
        >
          <option value="">Semua kategori</option>
          {QARI_CATEGORIES.map((value) => (
            <option key={value} value={value}>
              {CATEGORY_LABELS[value]}
            </option>
          ))}
        </select>
        <button
          type="submit"
          className="rounded-[10px] border border-primary px-4 py-2 text-sm font-medium text-primary transition-colors hover:bg-primary-soft"
        >
          Terapkan
        </button>
      </form>

      {fetchError && (
        <p className="rounded-xl border border-border bg-surface p-4 text-sm text-text-secondary">
          {fetchError}
        </p>
      )}

      {data && data.items.length === 0 && (
        <div className="rounded-2xl border border-border bg-surface p-12 text-center shadow-card">
          <p className="text-text-secondary">
            Belum ada qari terdaftar. Tambahkan qari pertama lewat tombol di atas.
          </p>
        </div>
      )}

      {data && data.items.length > 0 && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {data.items.map((qari) => (
              <Link
                key={qari.id}
                href={`/qari/${qari.id}`}
                className="rounded-2xl border border-border bg-surface p-6 shadow-card transition-colors hover:border-primary"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <h2 className="truncate font-semibold">{qari.name}</h2>
                    {qari.name_arabic && (
                      <p className="mt-0.5 truncate font-arabic text-lg" dir="rtl" lang="ar">
                        {qari.name_arabic}
                      </p>
                    )}
                  </div>
                  <span className="shrink-0 rounded-full bg-primary-soft px-3 py-1 text-xs font-medium text-primary">
                    {CATEGORY_LABELS[qari.category]}
                  </span>
                </div>
                {qari.country && (
                  <p className="mt-2 text-xs text-text-secondary">{qari.country}</p>
                )}
              </Link>
            ))}
          </div>

          {data.total > data.page_size && (
            <div className="flex items-center justify-center gap-4 text-sm">
              {data.page > 1 && (
                <Link
                  href={buildQuery(search, category, data.page - 1)}
                  className="text-primary hover:underline"
                >
                  ← Sebelumnya
                </Link>
              )}
              <span className="text-text-secondary">
                Halaman {data.page} · total {data.total} qari
              </span>
              {data.page * data.page_size < data.total && (
                <Link
                  href={buildQuery(search, category, data.page + 1)}
                  className="text-primary hover:underline"
                >
                  Berikutnya →
                </Link>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}

function buildQuery(search: string, category: string, page: number): string {
  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (category) params.set("category", category);
  if (page > 1) params.set("page", String(page));
  const suffix = params.toString();
  return suffix ? `/qari?${suffix}` : "/qari";
}
