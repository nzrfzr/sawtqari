"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import { QARI_CATEGORIES } from "@/types";
import { createQari } from "@/lib/api";
import { apiErrorMessage, useI18n } from "@/lib/i18n";
import type { TranslationKey } from "@/lib/i18n-strings";
import type { QariCategory } from "@/types";
import { ErrorText } from "@/components/ui/ErrorFeedback";

/** Form tambah qari (planning.md Fase 1: CRUD qari). */
export function QariForm() {
  const router = useRouter();
  const { t } = useI18n();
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
      setError(apiErrorMessage(t, err, "qari.saveFailed"));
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
        {t("qari.add")}
      </button>
    );
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-4 rounded-2xl border border-border bg-surface p-6 shadow-card"
    >
      <h2 className="text-xl font-semibold">{t("qari.formTitle")}</h2>

      <div className="grid gap-4 sm:grid-cols-2">
        <Field label={t("qari.fieldName")}>
          <input name="name" required maxLength={255} className={inputClass} />
        </Field>
        <Field label={t("qari.fieldNameArabic")}>
          <input
            name="name_arabic"
            maxLength={255}
            dir="rtl"
            lang="ar"
            className={`${inputClass} font-arabic`}
          />
        </Field>
        <Field label={t("qari.fieldCountry")}>
          <input name="country" maxLength={100} className={inputClass} />
        </Field>
        <Field label={t("qari.fieldCategory")}>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value as QariCategory)}
            className={inputClass}
          >
            {QARI_CATEGORIES.map((value) => (
              <option key={value} value={value}>
                {t(`category.label.${value}` as TranslationKey)}
              </option>
            ))}
          </select>
          <p className="mt-1 text-xs text-text-secondary">
            {t(`category.example.${category}` as TranslationKey)}
          </p>
        </Field>
        <Field label={t("qari.fieldPhoto")}>
          <input name="photo_url" maxLength={1024} className={inputClass} />
        </Field>
      </div>

      {error && <ErrorText>{error}</ErrorText>}

      <div className="flex gap-3">
        <button
          type="submit"
          disabled={submitting}
          className="rounded-[10px] bg-primary px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-hover disabled:opacity-60"
        >
          {submitting ? t("qari.saving") : t("qari.save")}
        </button>
        <button
          type="button"
          onClick={() => setOpen(false)}
          className="rounded-[10px] px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-muted"
        >
          {t("common.cancel")}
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
