"use client";

import { useCallback, useEffect, useState } from "react";

import type { HistoryList, RecognitionModeType } from "@/types";
import { getRecognitionHistory } from "@/lib/api";
import { apiErrorMessage, confidenceLabel, formatDateTime, useI18n } from "@/lib/i18n";
import { ConfidenceBadge } from "@/components/ui/ConfidenceBadge";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorBanner } from "@/components/ui/ErrorFeedback";
import { SkeletonRows } from "@/components/ui/Spinner";
import { IconHistory } from "@/components/ui/Icons";

const PAGE_SIZE = 20;

type ModeFilter = "all" | RecognitionModeType;

/**
 * Daftar riwayat recognition dengan filter mode & rentang tanggal
 * (api.md §5; planning.md Fase 4).
 */
export function HistoryExplorer() {
  const { t, lang } = useI18n();
  const [mode, setMode] = useState<ModeFilter>("all");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [page, setPage] = useState(1);

  const [data, setData] = useState<HistoryList | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await getRecognitionHistory({
        mode: mode === "all" ? undefined : mode,
        date_from: dateFrom || undefined,
        date_to: dateTo || undefined,
        page,
        page_size: PAGE_SIZE,
      });
      setData(result);
    } catch (err) {
      setError(apiErrorMessage(t, err, "history.loadFailed"));
      setData(null);
    } finally {
      setLoading(false);
    }
  }, [mode, dateFrom, dateTo, page, t]);

  useEffect(() => {
    void load();
  }, [load]);

  // Ganti filter kembali ke halaman pertama agar tidak keluar jangkauan.
  function applyFilter(updates: { mode?: ModeFilter; dateFrom?: string; dateTo?: string }) {
    if (updates.mode !== undefined) setMode(updates.mode);
    if (updates.dateFrom !== undefined) setDateFrom(updates.dateFrom);
    if (updates.dateTo !== undefined) setDateTo(updates.dateTo);
    setPage(1);
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1;

  const fieldClass =
    "rounded-[10px] border border-border bg-base px-3 py-2 text-sm focus:border-primary focus:outline-none";

  return (
    <div className="space-y-4">
      {/* Filter bar */}
      <div className="flex flex-wrap items-end gap-4 rounded-2xl border border-border bg-surface p-4 shadow-card">
        <label className="flex flex-col gap-1 text-xs text-text-secondary">
          {t("history.modeLabel")}
          <select
            value={mode}
            onChange={(e) => applyFilter({ mode: e.target.value as ModeFilter })}
            className={fieldClass}
          >
            <option value="all">{t("history.modeAll")}</option>
            <option value="microphone">{t("history.modeMicrophone")}</option>
            <option value="youtube">YouTube</option>
          </select>
        </label>
        <label className="flex flex-col gap-1 text-xs text-text-secondary">
          {t("history.dateFrom")}
          <input
            type="date"
            value={dateFrom}
            onChange={(e) => applyFilter({ dateFrom: e.target.value })}
            className={fieldClass}
          />
        </label>
        <label className="flex flex-col gap-1 text-xs text-text-secondary">
          {t("history.dateTo")}
          <input
            type="date"
            value={dateTo}
            onChange={(e) => applyFilter({ dateTo: e.target.value })}
            className={fieldClass}
          />
        </label>
      </div>

      {/* Tabel riwayat */}
      <div className="rounded-2xl border border-border bg-surface shadow-card">
        <div className="border-b border-border px-6 py-4">
          <h2 className="font-semibold">
            {t("history.results")} {data && !loading && <span className="text-text-secondary">({data.total})</span>}
          </h2>
        </div>

        {loading && <SkeletonRows rows={6} />}

        {!loading && error && (
          <div className="px-6 py-4">
            <ErrorBanner>{error}</ErrorBanner>
          </div>
        )}

        {!loading && !error && data && data.items.length === 0 && (
          <div className="px-6 py-6">
            <EmptyState
              icon={<IconHistory size={24} />}
              title={t("history.emptyTitle")}
              description={t("history.emptyDesc")}
            />
          </div>
        )}

        {!loading && data && data.items.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[560px] text-sm">
              <thead>
                <tr className="border-b border-border text-start text-text-secondary">
                  <th className="px-6 py-3 text-start font-medium">{t("history.colTime")}</th>
                  <th className="px-4 py-3 text-start font-medium">{t("history.colMode")}</th>
                  <th className="px-4 py-3 text-start font-medium">{t("history.colResult")}</th>
                  <th className="px-6 py-3 text-start font-medium">{t("history.colConfidence")}</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((item) => (
                  <tr key={item.id} className="border-b border-border last:border-b-0">
                    <td className="whitespace-nowrap px-6 py-3 text-text-secondary">
                      {formatDateTime(lang, item.created_at)}
                    </td>
                    <td className="px-4 py-3">
                      {item.mode === "microphone" ? t("history.modeMicrophone") : "YouTube"}
                    </td>
                    <td className={`px-4 py-3 font-medium ${item.result_name ? "" : "text-text-secondary"}`}>
                      {item.result_name ?? t("history.notFound")}
                    </td>
                    <td className="px-6 py-3">
                      <ConfidenceBadge
                        size="sm"
                        confidence={item.confidence}
                        label={confidenceLabel(t, item.confidence_label)}
                      />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination */}
        {data && !loading && totalPages > 1 && (
          <div className="flex items-center justify-between border-t border-border px-6 py-3 text-sm">
            <button
              type="button"
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page <= 1}
              className="rounded-[10px] border border-border px-3 py-1.5 transition-colors hover:bg-muted disabled:opacity-40"
            >
              {t("common.prev")}
            </button>
            <span className="text-text-secondary">
              {t("common.pageInfo", { page: data.page, total: totalPages })}
            </span>
            <button
              type="button"
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={page >= totalPages}
              className="rounded-[10px] border border-border px-3 py-1.5 transition-colors hover:bg-muted disabled:opacity-40"
            >
              {t("common.next")}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
