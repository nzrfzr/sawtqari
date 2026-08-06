"use client";

import { Fragment, useCallback, useEffect, useState } from "react";

import type { DatasetSummary, DatasetSummaryList, UploadLog } from "@/types";
import { getDatasetLogs, listAllDatasets } from "@/lib/api";
import { apiErrorMessage, formatDateTime, formatTime, useI18n } from "@/lib/i18n";
import { StatusBadge } from "@/components/StatusBadge";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorBanner } from "@/components/ui/ErrorFeedback";
import { SkeletonRows } from "@/components/ui/Spinner";
import { IconLogs } from "@/components/ui/Icons";

const PAGE_SIZE = 20;
const POLL_INTERVAL_MS = 2000;

/**
 * Daftar dataset lintas qari + detail langkah upload_log per dataset
 * (planning.md Fase 4; data via GET /api/datasets & /api/datasets/{id}/logs).
 */
export function PreprocessingLogs() {
  const { t, lang } = useI18n();
  const [data, setData] = useState<DatasetSummaryList | null>(null);
  const [page, setPage] = useState(1);
  const [error, setError] = useState<string | null>(null);

  // Dataset yang sedang dibuka detail lognya + cache hasil fetch.
  const [openId, setOpenId] = useState<string | null>(null);
  const [logs, setLogs] = useState<Record<string, UploadLog[]>>({});
  const [logError, setLogError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const result = await listAllDatasets({ page, page_size: PAGE_SIZE });
      setData(result);
      setError(null);
    } catch (err) {
      setError(apiErrorMessage(t, err, "logs.loadFailed"));
    }
  }, [page, t]);

  useEffect(() => {
    void load();
  }, [load]);

  // Polling selama ada dataset yang masih antri/diproses (progres real-time).
  const hasActiveJob = data?.items.some(
    (d) => d.status === "pending" || d.status === "processing",
  );

  useEffect(() => {
    if (!hasActiveJob) return;
    const timer = setInterval(() => void load(), POLL_INTERVAL_MS);
    return () => clearInterval(timer);
  }, [hasActiveJob, load]);

  async function toggleLogs(dataset: DatasetSummary) {
    if (openId === dataset.id) {
      setOpenId(null);
      return;
    }
    setOpenId(dataset.id);
    setLogError(null);
    if (logs[dataset.id]) return; // sudah pernah diambil
    try {
      setLogs((prev) => ({ ...prev, [dataset.id]: [] }));
      const items = await getDatasetLogs(dataset.id);
      setLogs((prev) => ({ ...prev, [dataset.id]: items }));
    } catch (err) {
      setLogError(apiErrorMessage(t, err, "logs.detailFailed"));
    }
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1;

  return (
    <div className="rounded-2xl border border-border bg-surface shadow-card">
      <div className="border-b border-border px-6 py-4">
        <h2 className="font-semibold">
          {t("logs.datasetHeading")} ({data ? data.total : "..."})
        </h2>
      </div>

      {error && (
        <div className="px-6 py-4">
          <ErrorBanner>{error}</ErrorBanner>
        </div>
      )}

      {!error && data === null && <SkeletonRows rows={5} />}

      {!error && data && data.items.length === 0 && (
        <div className="px-6 py-6">
          <EmptyState
            icon={<IconLogs size={24} />}
            title={t("logs.emptyTitle")}
            description={t("logs.emptyDesc")}
          />
        </div>
      )}

      {!error && data && data.items.length > 0 && (
      <div className="overflow-x-auto">
        <table className="w-full min-w-[600px] text-sm">
          <thead>
            <tr className="border-b border-border text-start text-text-secondary">
              <th className="px-6 py-3 text-start font-medium">{t("logs.colDataset")}</th>
              <th className="px-4 py-3 text-start font-medium">{t("logs.colQari")}</th>
              <th className="px-4 py-3 text-start font-medium">{t("logs.colStatus")}</th>
              <th className="px-4 py-3 text-start font-medium">{t("logs.colEmbedding")}</th>
              <th className="px-6 py-3 text-start font-medium">{t("logs.colUploaded")}</th>
            </tr>
          </thead>
          <tbody>
            {data?.items.map((dataset) => (
              <Fragment key={dataset.id}>
                <tr
                  onClick={() => void toggleLogs(dataset)}
                  className="cursor-pointer border-b border-border transition-colors last:border-b-0 hover:bg-muted"
                >
                  <td className="px-6 py-3">
                    <p className="font-medium">{dataset.name}</p>
                    {dataset.status === "failed" && (
                      <p className="mt-0.5 text-xs text-text-secondary">{t("logs.clickForLog")}</p>
                    )}
                  </td>
                  <td className="px-4 py-3">{dataset.qari_name}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={dataset.status} />
                  </td>
                  <td className="px-4 py-3">{dataset.segment_count}</td>
                  <td className="whitespace-nowrap px-6 py-3 text-text-secondary">
                    {formatDateTime(lang, dataset.uploaded_at)}
                  </td>
                </tr>

                {/* Detail langkah upload_log untuk baris yang dibuka */}
                {openId === dataset.id && (
                  <tr className="border-b border-border bg-muted last:border-b-0">
                    <td colSpan={5} className="px-6 py-4">
                      {logError && <p className="text-sm text-text-secondary">{logError}</p>}
                      {logs[dataset.id]?.length === 0 && (
                        <p className="text-sm text-text-secondary">
                          {t("logs.noLogs")}
                        </p>
                      )}
                      {logs[dataset.id] && logs[dataset.id].length > 0 && (
                        <ol className="space-y-1.5">
                          {logs[dataset.id].map((log) => (
                            <li key={log.id} className="flex flex-wrap items-baseline gap-2 text-sm">
                              <span
                                className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                                  log.status === "success"
                                    ? "bg-primary-soft text-primary"
                                    : "bg-muted text-text-secondary"
                                }`}
                              >
                                {log.status === "success" ? t("logs.stepOk") : t("logs.stepFailed")}
                              </span>
                              <span className="font-medium">{log.step}</span>
                              {log.message && (
                                <span className="text-text-secondary">{log.message}</span>
                              )}
                              <span className="ms-auto text-xs text-text-secondary">
                                {formatTime(lang, log.logged_at)}
                              </span>
                            </li>
                          ))}
                        </ol>
                      )}
                    </td>
                  </tr>
                )}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
      )}

      {/* Pagination */}
      {data && totalPages > 1 && (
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
  );
}
