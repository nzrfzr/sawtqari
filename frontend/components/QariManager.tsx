"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";

import { listQari } from "@/lib/api";
import type { Paginated, Qari } from "@/types";
import { QARI_CATEGORIES } from "@/types";
import { useI18n } from "@/lib/i18n";
import type { TranslationKey } from "@/lib/i18n-strings";
import { AdminGate } from "@/components/AdminGate";
import { QariForm } from "@/components/QariForm";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorBanner } from "@/components/ui/ErrorFeedback";
import { IconSearch, IconUser } from "@/components/ui/Icons";

/** Daftar qari + filter + form tambah — konten halaman /qari (khusus admin).
 * Dipindah dari server component agar semua teks mengikuti bahasa aktif. */
export function QariManager() {
  const { t } = useI18n();
  const searchParams = useSearchParams();
  const search = searchParams.get("search") ?? "";
  const category = searchParams.get("category") ?? "";
  const page = Math.max(1, Number(searchParams.get("page") ?? 1));

  const [data, setData] = useState<Paginated<Qari> | null>(null);
  const [fetchError, setFetchError] = useState<string | null>(null);

  useEffect(() => {
    let aktif = true;
    listQari({ search: search || undefined, category: category || undefined, page })
      .then((result) => {
        if (!aktif) return;
        setData(result);
        setFetchError(null);
      })
      .catch(() => {
        if (!aktif) return;
        setData(null);
        setFetchError(t("qari.backendDown"));
      });
    return () => {
      aktif = false;
    };
  }, [search, category, page, t]);

  const fieldClass =
    "rounded-[10px] border border-border bg-surface px-3 py-2 text-sm focus:border-primary focus:outline-none";

  return (
    // Halaman manajemen qari khusus admin — cek sesi di client (O2/D32).
    <AdminGate>
      <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-3xl font-bold tracking-tight">{t("qari.title")}</h1>
        <QariForm />
      </div>

      {/* Filter pencarian & kategori — query params agar URL bisa dibagikan */}
      <form method="GET" action="/qari" className="flex flex-wrap gap-3">
        <div className="relative">
          <IconSearch
            size={16}
            className="pointer-events-none absolute start-3 top-1/2 -translate-y-1/2 text-text-secondary"
          />
          <input
            name="search"
            defaultValue={search}
            placeholder={t("qari.searchPlaceholder")}
            className={`${fieldClass} w-64 ps-9`}
          />
        </div>
        <select name="category" defaultValue={category} className={fieldClass}>
          <option value="">{t("qari.allCategories")}</option>
          {QARI_CATEGORIES.map((value) => (
            <option key={value} value={value}>
              {t(`category.label.${value}` as TranslationKey)}
            </option>
          ))}
        </select>
        <button
          type="submit"
          className="rounded-[10px] border border-primary px-4 py-2 text-sm font-medium text-primary transition-colors hover:bg-primary-soft"
        >
          {t("qari.apply")}
        </button>
      </form>

      {fetchError && <ErrorBanner>{fetchError}</ErrorBanner>}

      {data && data.items.length === 0 && (
        <EmptyState
          icon={<IconUser size={24} />}
          title={t("qari.emptyTitle")}
          description={t("qari.emptyDesc")}
        />
      )}

      {data && data.items.length > 0 && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {data.items.map((qari) => (
              <QariCard key={qari.id} qari={qari} />
            ))}
          </div>

          {data.total > data.page_size && (
            <div className="flex items-center justify-center gap-4 text-sm">
              {data.page > 1 && (
                <Link
                  href={buildQuery(search, category, data.page - 1)}
                  className="text-primary hover:underline"
                >
                  {t("common.prev")}
                </Link>
              )}
              <span className="text-text-secondary">
                {t("qari.pageInfo", { page: data.page, total: data.total })}
              </span>
              {data.page * data.page_size < data.total && (
                <Link
                  href={buildQuery(search, category, data.page + 1)}
                  className="text-primary hover:underline"
                >
                  {t("common.next")}
                </Link>
              )}
            </div>
          )}
        </>
      )}
      </div>
    </AdminGate>
  );
}

/** Card qari — design.md §5: foto, nama latin + arab, badge kategori, negara. */
function QariCard({ qari }: { qari: Qari }) {
  const { t } = useI18n();
  return (
    <Link
      href={`/qari/${qari.id}`}
      className="group rounded-2xl border border-border bg-surface p-5 shadow-card transition-colors hover:border-primary"
    >
      <div className="flex items-start gap-4">
        {/* Foto / placeholder */}
        {qari.photo_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={qari.photo_url}
            alt={qari.name}
            className="h-14 w-14 shrink-0 rounded-xl object-cover"
          />
        ) : (
          <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl bg-primary-soft text-primary">
            <IconUser size={26} />
          </span>
        )}

        <div className="min-w-0 flex-1">
          <div className="flex items-start justify-between gap-2">
            <h2 className="truncate font-semibold group-hover:text-primary">{qari.name}</h2>
            <span className="shrink-0 rounded-full bg-primary-soft px-3 py-1 text-xs font-medium text-primary">
              {t(`category.label.${qari.category}` as TranslationKey)}
            </span>
          </div>
          {qari.name_arabic && (
            <p className="mt-0.5 truncate font-arabic text-lg" dir="rtl" lang="ar">
              {qari.name_arabic}
            </p>
          )}
          {qari.country && (
            <p className="mt-1 text-xs text-text-secondary">{qari.country}</p>
          )}
        </div>
      </div>
    </Link>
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
