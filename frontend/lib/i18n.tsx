"use client";

/**
 * Sistem multi-bahasa SawtQari: Indonesia (default), Inggris, Arab.
 * Tanpa dependensi eksternal — React context + kamus statis di i18n-strings.ts.
 *
 * - Preferensi disimpan di localStorage("lang"); skrip pre-hydration di
 *   layout.tsx menerapkan lang/dir sebelum render agar tidak ada flash.
 * - Bahasa Arab mengaktifkan arah RTL lewat `document.documentElement.dir`.
 */
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { ApiClientError } from "@/lib/api";
import { STRINGS, type Lang, type TranslationKey } from "@/lib/i18n-strings";

export type { Lang };

export const LANGUAGES: { code: Lang; native: string; short: string; dir: "ltr" | "rtl" }[] = [
  { code: "id", native: "Indonesia", short: "ID", dir: "ltr" },
  { code: "en", native: "English", short: "EN", dir: "ltr" },
  { code: "ar", native: "العربية", short: "ع", dir: "rtl" },
];

const STORAGE_KEY = "lang";

/** Locale untuk format tanggal/angka per bahasa. */
export const LANG_LOCALE: Record<Lang, string> = { id: "id-ID", en: "en-US", ar: "ar" };

export type Translate = (key: TranslationKey, params?: Record<string, string | number>) => string;

interface I18nValue {
  lang: Lang;
  dir: "ltr" | "rtl";
  setLang: (lang: Lang) => void;
  t: Translate;
}

const I18nContext = createContext<I18nValue | null>(null);

function readStoredLang(): Lang {
  if (typeof window === "undefined") return "id";
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored === "id" || stored === "en" || stored === "ar") return stored;
  } catch {
    // private mode / storage dinonaktifkan — pakai default
  }
  return "id";
}

function applyToDocument(lang: Lang) {
  const meta = LANGUAGES.find((l) => l.code === lang) ?? LANGUAGES[0];
  document.documentElement.lang = lang;
  document.documentElement.dir = meta.dir;
}

/** Provider bahasa — dipasang sekali di root layout, membungkus seluruh app. */
export function LanguageProvider({ children }: { children: React.ReactNode }) {
  // Default SSR = "id"; nilai localStorage dibaca setelah mount (hindari mismatch).
  const [lang, setLangState] = useState<Lang>("id");

  useEffect(() => {
    const stored = readStoredLang();
    setLangState(stored);
    applyToDocument(stored);
  }, []);

  const setLang = useCallback((next: Lang) => {
    setLangState(next);
    applyToDocument(next);
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // abaikan — preferensi hilang saat reload, bukan masalah kritis
    }
  }, []);

  const value = useMemo<I18nValue>(() => {
    const dir = (LANGUAGES.find((l) => l.code === lang) ?? LANGUAGES[0]).dir;
    const t: Translate = (key, params) => {
      let text = STRINGS[lang][key] ?? STRINGS.id[key] ?? key;
      if (params) {
        for (const [name, val] of Object.entries(params)) {
          text = text.replaceAll(`{${name}}`, String(val));
        }
      }
      return text;
    };
    return { lang, dir, setLang, t };
  }, [lang, setLang]);

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

/** Hook akses bahasa + fungsi terjemahan. Wajib di dalam LanguageProvider. */
export function useI18n(): I18nValue {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n harus dipakai di dalam <LanguageProvider>.");
  return ctx;
}

// --- Helper format tanggal mengikuti bahasa aktif ---

export function formatDateTime(lang: Lang, value: string | Date): string {
  return new Date(value).toLocaleString(LANG_LOCALE[lang]);
}

export function formatDate(lang: Lang, value: string | Date): string {
  return new Date(value).toLocaleDateString(LANG_LOCALE[lang]);
}

export function formatTime(lang: Lang, value: string | Date): string {
  return new Date(value).toLocaleTimeString(LANG_LOCALE[lang]);
}

// --- Label confidence: backend mengirim teks Indonesia baku (D27/D33);
//     FE memetakannya ke kunci terjemahan agar ikut bahasa aktif. ---

const CONFIDENCE_KEYS: Record<string, TranslationKey> = {
  "Sangat yakin": "confidence.high",
  "Kemungkinan besar": "confidence.medium",
  "Tidak ditemukan kecocokan": "confidence.none",
};

export function confidenceLabel(t: Translate, backendLabel: string): string {
  const key = CONFIDENCE_KEYS[backendLabel];
  return key ? t(key) : backendLabel;
}

// --- Pesan error API: kode envelope (api.md §8) dipetakan ke terjemahan;
//     kode tak dikenal menampilkan pesan backend apa adanya. ---

export function apiErrorMessage(t: Translate, err: unknown, fallbackKey: TranslationKey): string {
  if (err instanceof ApiClientError) {
    const key = `err.${err.code}` as TranslationKey;
    if (STRINGS.id[key]) return t(key);
    return err.message;
  }
  return t(fallbackKey);
}
