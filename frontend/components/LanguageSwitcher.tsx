"use client";

import { LANGUAGES, useI18n } from "@/lib/i18n";

/**
 * Pengalih bahasa (Indonesia / English / العربية) — segmented control kecil
 * di header. Pilihan disimpan permanen lewat LanguageProvider (localStorage).
 */
export function LanguageSwitcher() {
  const { lang, setLang, t } = useI18n();

  return (
    <div
      role="group"
      aria-label={t("language.aria")}
      className="flex items-center gap-0.5 rounded-full border border-border bg-surface p-0.5"
    >
      {LANGUAGES.map(({ code, native, short }) => {
        const active = lang === code;
        return (
          <button
            key={code}
            type="button"
            onClick={() => setLang(code)}
            title={native}
            aria-pressed={active}
            className={`rounded-full px-2 py-1 text-xs font-semibold transition-colors ${
              active ? "bg-primary text-white" : "text-text-secondary hover:bg-muted hover:text-primary"
            }`}
          >
            {short}
          </button>
        );
      })}
    </div>
  );
}
