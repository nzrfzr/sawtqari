"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { ApiClientError, getQari } from "@/lib/api";
import type { QariDetail } from "@/types";
import { formatDate, useI18n } from "@/lib/i18n";
import type { TranslationKey } from "@/lib/i18n-strings";
import { AdminGate } from "@/components/AdminGate";
import { DatasetManager } from "@/components/DatasetManager";
import { DeleteQariButton } from "@/components/DeleteQariButton";
import { ErrorBanner } from "@/components/ui/ErrorFeedback";
import { SkeletonBlock } from "@/components/ui/Spinner";
import { IconArrowLeft, IconUser } from "@/components/ui/Icons";

/** Konten halaman detail qari: profil + dataset. Fetch di client (dulu SSR)
 * agar label & tanggal mengikuti bahasa aktif; sesi admin dicek AdminGate. */
export function QariDetailManager({ qariId }: { qariId: string }) {
  const router = useRouter();
  const { t, lang } = useI18n();
  const [qari, setQari] = useState<QariDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let aktif = true;
    getQari(qariId)
      .then((result) => {
        if (aktif) setQari(result);
      })
      .catch((err) => {
        if (!aktif) return;
        if (err instanceof ApiClientError && err.status === 404) {
          // Qari tak dikenal — tampilkan halaman 404 standar Next.
          router.replace("/qari");
          return;
        }
        setError(t("qari.backendDown"));
      });
    return () => {
      aktif = false;
    };
  }, [qariId, router, t]);

  return (
    // Manajemen dataset khusus admin — cek sesi di client (O2/D32).
    <AdminGate>
      <div className="space-y-6">
      <Link
        href="/qari"
        className="inline-flex items-center gap-1.5 text-sm text-text-secondary transition-colors hover:text-primary"
      >
        <IconArrowLeft size={16} className="rtl:rotate-180" />
        {t("qariDetail.back")}
      </Link>

      {error && <ErrorBanner>{error}</ErrorBanner>}

      {!error && !qari && <SkeletonBlock className="h-56" />}

      {qari && (
        <>
        {/* Card profil — border-radius atas besar ala lengkung mihrab (design.md §4) */}
        <section className="relative overflow-hidden rounded-t-[3rem] rounded-b-2xl border border-border bg-surface p-8 shadow-card">
          <div
            className="pattern-geo pointer-events-none absolute -right-10 -top-10 h-48 w-48 opacity-[0.06]"
            aria-hidden
          />
          <div className="relative flex flex-wrap items-start justify-between gap-4">
            <div className="flex items-start gap-4">
              {/* Foto / placeholder */}
              {qari.photo_url ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={qari.photo_url}
                  alt={qari.name}
                  className="h-20 w-20 shrink-0 rounded-2xl object-cover"
                />
              ) : (
                <span className="flex h-20 w-20 shrink-0 items-center justify-center rounded-2xl bg-primary-soft text-primary">
                  <IconUser size={36} />
                </span>
              )}
              <div>
                <h1 className="text-3xl font-bold tracking-tight">{qari.name}</h1>
                {qari.name_arabic && (
                  <p className="mt-1 font-arabic text-2xl text-text-secondary" dir="rtl" lang="ar">
                    {qari.name_arabic}
                  </p>
                )}
                <div className="mt-3 flex flex-wrap items-center gap-3 text-sm text-text-secondary">
                  <span className="rounded-full bg-primary-soft px-3 py-1 text-xs font-medium text-primary">
                    {t(`category.label.${qari.category}` as TranslationKey)}
                  </span>
                  {qari.country && <span>{qari.country}</span>}
                </div>
              </div>
            </div>
            <DeleteQariButton qariId={qari.id} qariName={qari.name} />
          </div>

          <div className="relative mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3">
            <Stat label={t("qariDetail.statDataset")} value={qari.dataset_count} />
            <Stat label={t("qariDetail.statEmbedding")} value={qari.embedding_count} />
            <Stat
              label={t("qariDetail.statRegistered")}
              value={formatDate(lang, qari.created_at)}
            />
          </div>
        </section>

        <DatasetManager qariId={qari.id} />
        </>
      )}
      </div>
    </AdminGate>
  );
}

function Stat({ label, value }: { label: string; value: number | string }) {
  return (
    <div className="rounded-xl bg-muted px-4 py-3">
      <p className="text-xs text-text-secondary">{label}</p>
      <p className="mt-1 text-lg font-semibold tabular-nums">{value}</p>
    </div>
  );
}
