"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import { QARI_CATEGORIES } from "@/types";
import { CATEGORY_EXAMPLES, CATEGORY_LABELS } from "@/lib/categories";
import { ApiClientError, createQari } from "@/lib/api";
import type { QariCategory } from "@/types";

/** Form tambah qari (planning.md Fase 1: CRUD qari). */
export function QariForm() {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [category, setCategory] = useState<QariCategory>("rawafed");

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);

    const form = new FormData(event.currentTarget);
    try {
      await createQari({
        name: String(form.get("name") ?? "").trim(),
        name_arabic: String(form.get("name_arabic") ?? "").trim() || undefined,
        country: String(form.get("country") ?? "").trim() || undefined,
        category,
        photo_url: String(form.get("photo_url") ?? "").trim() || undefined,
      });
      setOpen(false);
      router.refresh();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Gagal menyimpan qari.");
    } finally {
      setSubmitting(false);
    }
  }

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="rounded-[10px] bg-primary px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-hover"
      >
        + Tambah Qari
      </button>
    );
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-4 rounded-2xl border border-border bg-surface p-6 shadow-card"
    >
      <h2 className="text-xl font-semibold">Tambah Qari</h2>

      <div className="grid gap-4 sm:grid-cols-2">
        <Field label="Nama (Latin) *">
          <input name="name" required maxLength={255} className={inputClass} />
        </Field>
        <Field label="Nama Arab">
          <input
            name="name_arabic"
            maxLength={255}
            dir="rtl"
            lang="ar"
            className={`${inputClass} font-arabic`}
          />
        </Field>
        <Field label="Negara">
          <input name="country" maxLength={100} className={inputClass} />
        </Field>
        <Field label="Kategori *">
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value as QariCategory)}
            className={inputClass}
          >
            {QARI_CATEGORIES.map((value) => (
              <option key={value} value={value}>
                {CATEGORY_LABELS[value]}
              </option>
            ))}
          </select>
          <p className="mt-1 text-xs text-text-secondary">{CATEGORY_EXAMPLES[category]}</p>
        </Field>
        <Field label="URL Foto (opsional)">
          <input name="photo_url" maxLength={1024} className={inputClass} />
        </Field>
      </div>

      {error && <p className="text-sm text-[#8C1F1F] dark:text-[#C4514F]">{error}</p>}

      <div className="flex gap-3">
        <button
          type="submit"
          disabled={submitting}
          className="rounded-[10px] bg-primary px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-hover disabled:opacity-60"
        >
          {submitting ? "Menyimpan..." : "Simpan"}
        </button>
        <button
          type="button"
          onClick={() => setOpen(false)}
          className="rounded-[10px] px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-muted"
        >
          Batal
        </button>
      </div>
    </form>
  );
}

const inputClass =
  "w-full rounded-[10px] border border-border bg-base px-3 py-2 text-sm " +
  "focus:border-primary focus:outline-none";

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block text-sm">
      <span className="mb-1 block font-medium">{label}</span>
      {children}
    </label>
  );
}
