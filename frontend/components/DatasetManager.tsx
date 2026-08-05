"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import type { Dataset } from "@/types";
import {
  ApiClientError,
  deleteDataset,
  getDataset,
  listDatasets,
  uploadDataset,
} from "@/lib/api";
import { StatusBadge } from "@/components/StatusBadge";
import { DeleteButton } from "@/components/DeleteButton";

const POLL_INTERVAL_MS = 2000;

/**
 * Manajemen dataset satu qari: upload, daftar, status preprocessing real-time
 * (polling selama ada job pending/processing — planning.md Fase 1).
 */
export function DatasetManager({ qariId }: { qariId: string }) {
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
      setLoadError(err instanceof ApiClientError ? err.message : "Gagal memuat dataset.");
    }
  }, [qariId]);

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
      setUploadError("Isi nama dataset dulu sebelum upload.");
      return;
    }
    setUploading(true);
    setUploadError(null);
    try {
      await uploadDataset(qariId, file, name);
      if (fileInputRef.current) fileInputRef.current.value = "";
      await refresh();
    } catch (err) {
      setUploadError(err instanceof ApiClientError ? err.message : "Upload gagal.");
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(id: string) {
    await deleteDataset(id);
    await refresh();
  }

  async function handleFetchLogs(id: string) {
    const dataset = await getDataset(id);
    alert(dataset.failure_reason ?? "Tidak ada pesan kegagalan.");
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
        className={`rounded-2xl border-2 border-dashed p-6 text-center transition-colors ${
          dragOver ? "border-primary bg-primary-soft" : "border-border bg-surface"
        }`}
      >
        <p className="text-sm text-text-secondary">
          Tarik file audio ke sini, atau pilih file (mp3, wav, m4a, flac, ogg)
        </p>
        <p className="mt-1 text-xs text-text-secondary">
          Minimal 30 detik suara bersih; file diproses async dan audio mentah dihapus setelahnya.
        </p>
        <div className="mt-4 flex flex-wrap items-center justify-center gap-3">
          <input
            ref={nameInputRef}
            placeholder="Nama dataset (cth. Rekaman Masjid Nabawi 2020)"
            className="w-72 max-w-full rounded-[10px] border border-border bg-base px-3 py-2 text-sm focus:border-primary focus:outline-none"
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
            className="rounded-[10px] bg-primary px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-hover disabled:opacity-60"
          >
            {uploading ? "Mengunggah..." : "Pilih File Audio"}
          </button>
        </div>
        {uploadError && <p className="mt-3 text-sm text-[#8C1F1F] dark:text-[#C4514F]">{uploadError}</p>}
      </div>

      {/* Daftar dataset */}
      <div className="rounded-2xl border border-border bg-surface shadow-card">
        <div className="border-b border-border px-6 py-4">
          <h2 className="font-semibold">Dataset ({datasets?.length ?? "..."})</h2>
        </div>

        {loadError && <p className="px-6 py-4 text-sm text-text-secondary">{loadError}</p>}
        {datasets && datasets.length === 0 && (
          <p className="px-6 py-8 text-center text-sm text-text-secondary">
            Belum ada dataset. Upload rekaman pertama di atas.
          </p>
        )}

        <ul className="divide-y divide-border">
          {datasets?.map((dataset) => (
            <li key={dataset.id} className="flex items-center gap-4 px-6 py-4">
              <div className="min-w-0 flex-1">
                <p className="truncate font-medium">{dataset.name}</p>
                <p className="mt-0.5 text-xs text-text-secondary">
                  Diunggah {new Date(dataset.uploaded_at).toLocaleString("id-ID")}
                  {dataset.status === "done" && ` · ${dataset.segment_count} segmen`}
                </p>
                {dataset.status === "failed" && dataset.failure_reason && (
                  <p className="mt-1 text-xs text-text-secondary">
                    Alasan: {dataset.failure_reason}
                  </p>
                )}
              </div>
              <StatusBadge status={dataset.status} />
              {dataset.status === "failed" && (
                <button
                  type="button"
                  onClick={() => void handleFetchLogs(dataset.id)}
                  className="text-xs text-text-secondary underline-offset-2 hover:text-primary hover:underline"
                >
                  Detail
                </button>
              )}
              <DeleteButton
                small
                label="Hapus"
                confirmMessage={`Hapus dataset "${dataset.name}" beserta segmennya?`}
                onConfirm={() => handleDelete(dataset.id)}
              />
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
