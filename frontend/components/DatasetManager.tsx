"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import type { Dataset } from "@/types";
import { deleteDataset, listDatasets, uploadDataset } from "@/lib/api";
import { apiErrorMessage, formatDateTime, useI18n } from "@/lib/i18n";
import { StatusBadge } from "@/components/StatusBadge";
import { DeleteButton } from "@/components/DeleteButton";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorBanner, ErrorText } from "@/components/ui/ErrorFeedback";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { SkeletonRows } from "@/components/ui/Spinner";
import { IconMusic, IconUpload } from "@/components/ui/Icons";

const POLL_INTERVAL_MS = 2000;

/**
 * Manajemen dataset satu qari: upload, daftar, status preprocessing real-time
 * (polling selama ada job pending/processing — planning.md Fase 1).
 */
export function DatasetManager({ qariId }: { qariId: string }) {
  const { t, lang } = useI18n();
  const [datasets, setDatasets] = useState<Dataset[] | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const nameInputRef = useRef<HTMLInputElement>(null);

  const refresh = useCallback(async () => {
    try {
      const items = await listDatasets(qariId);
      setDatasets(items);
      setLoadError(null);
    } catch (err) {
      setLoadError(apiErrorMessage(t, err, "dataset.loadFailed"));
    }
  }, [qariId, t]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  // Polling status selama ada dataset yang belum selesai (design.md: progress bertahap).
  const hasActiveJob = datasets?.some(
    (d) => d.status === "pending" || d.status === "processing",
  );

  useEffect(() => {
    if (!hasActiveJob) return;
    const timer = setInterval(() => void refresh(), POLL_INTERVAL_MS);
    return () => clearInterval(timer);
  }, [hasActiveJob, refresh]);

  async function handleUpload(file: File) {
    const name = nameInputRef.current?.value.trim();
    if (!name) {
      setUploadError(t("dataset.nameRequired"));
      return;
    }
    setUploading(true);
    setUploadError(null);
    try {
      await uploadDataset(qariId, file, name);
      if (fileInputRef.current) fileInputRef.current.value = "";
      await refresh();
    } catch (err) {
      setUploadError(apiErrorMessage(t, err, "dataset.uploadFailed"));
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(id: string) {
    await deleteDataset(id);
    await refresh();
  }

  return (
    <div className="space-y-6">
      {/* Upload dropzone — design.md §5 */}
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          const file = e.dataTransfer.files[0];
          if (file) void handleUpload(file);
        }}
        className={`rounded-2xl border-2 border-dashed p-6 text-center transition-colors sm:p-8 ${
          dragOver ? "border-primary bg-primary-soft" : "border-border bg-surface"
        }`}
      >
        <div
          className={`mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full transition-colors ${
            dragOver ? "bg-primary text-white" : "bg-primary-soft text-primary"
          }`}
        >
          <IconUpload size={22} />
        </div>
        <p className="text-sm font-medium">{t("dataset.dropTitle")}</p>
        <p className="mt-1 text-xs text-text-secondary">
          {t("dataset.dropHint")}
        </p>
        <div className="mt-4 flex flex-col items-center justify-center gap-3 sm:flex-row">
          <input
            ref={nameInputRef}
            placeholder={t("dataset.namePlaceholder")}
            className="w-full max-w-sm rounded-[10px] border border-border bg-base px-3 py-2 text-sm focus:border-primary focus:outline-none"
          />
          <input
            ref={fileInputRef}
            type="file"
            accept=".mp3,.wav,.m4a,.flac,.ogg,.opus,.aac,.wma"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) void handleUpload(file);
            }}
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="shrink-0 rounded-[10px] bg-primary px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-hover disabled:opacity-60"
          >
            {uploading ? t("dataset.uploading") : t("dataset.chooseFile")}
          </button>
        </div>
        {uploading && (
          <div className="mx-auto mt-4 max-w-sm">
            <ProgressBar label={t("dataset.uploadProgress")} />
          </div>
        )}
        {uploadError && (
          <div className="mt-3 flex justify-center">
            <ErrorText>{uploadError}</ErrorText>
          </div>
        )}
      </div>

      {/* Daftar dataset */}
      <div className="rounded-2xl border border-border bg-surface shadow-card">
        <div className="border-b border-border px-6 py-4">
          <h2 className="font-semibold">
            {t("dataset.listTitle")} {datasets !== null && <span className="text-text-secondary">({datasets.length})</span>}
          </h2>
        </div>

        {loadError && (
          <div className="px-6 py-4">
            <ErrorBanner>{loadError}</ErrorBanner>
          </div>
        )}

        {!loadError && datasets === null && <SkeletonRows rows={3} />}

        {datasets && datasets.length === 0 && (
          <div className="px-6 py-6">
            <EmptyState
              icon={<IconMusic size={24} />}
              title={t("dataset.emptyTitle")}
              description={t("dataset.emptyDesc")}
            />
          </div>
        )}

        <ul className="divide-y divide-border">
          {datasets?.map((dataset) => {
            const active = dataset.status === "pending" || dataset.status === "processing";
            return (
              <li key={dataset.id} className="px-6 py-4">
                <div className="flex items-center gap-4">
                  <div className="min-w-0 flex-1">
                    <p className="truncate font-medium">{dataset.name}</p>
                    <p className="mt-0.5 text-xs text-text-secondary">
                      {t("dataset.uploadedAt", { time: formatDateTime(lang, dataset.uploaded_at) })}
                      {dataset.status === "done" &&
                        ` · ${t("dataset.segments", { count: dataset.segment_count })}`}
                    </p>
                    {dataset.status === "failed" && dataset.failure_reason && (
                      <p className="mt-1 text-xs text-danger">
                        {t("dataset.reason")}: {dataset.failure_reason}
                      </p>
                    )}
                  </div>
                  <StatusBadge status={dataset.status} />
                  <DeleteButton
                    small
                    label={t("dataset.delete")}
                    confirmMessage={t("dataset.deleteConfirm", { name: dataset.name })}
                    onConfirm={() => handleDelete(dataset.id)}
                  />
                </div>
                {/* Animasi progres saat dataset masih diproses (micro-interaction). */}
                {active && (
                  <div className="mt-3">
                    <ProgressBar label={t("dataset.processing")} />
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}
