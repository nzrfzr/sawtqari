"use client";

import { useEffect, useState } from "react";

import { getAppConfig, updateAppConfig } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import { SkeletonBlock } from "@/components/ui/Spinner";
import { LogoMark } from "@/components/LogoMark";
import type { LogoDisplayMode } from "@/types";

const LOGO_MODES: { value: LogoDisplayMode; labelKey: "settings.logoText" | "settings.logoTextLogo" | "settings.logoLogo" }[] = [
  { value: "text", labelKey: "settings.logoText" },
  { value: "text_logo", labelKey: "settings.logoTextLogo" },
  { value: "logo", labelKey: "settings.logoLogo" },
];

/** Kartu pengaturan tampilan untuk dashboard admin (keputusan D37).
 * Mode logo header dipilih di sini dan langsung tersimpan ke `app_config`
 * via `PUT /api/config` — terbaca semua pengunjung tanpa redeploy. */
export function AppearanceSettings() {
  const { t } = useI18n();
  const [mode, setMode] = useState<LogoDisplayMode | null>(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let aktif = true;
    getAppConfig()
      .then((config) => {
        if (aktif) setMode(config.logo_display_mode);
      })
      .catch(() => {
        if (aktif) setMode("text"); // fallback default seed (D37)
      });
    return () => {
      aktif = false;
    };
  }, []);

  async function handleSelect(next: LogoDisplayMode) {
    if (next === mode || saving) return;
    const previous = mode;
    setMode(next); // optimistis — kembalikan kalau gagal
    setSaving(true);
    setError(null);
    try {
      await updateAppConfig({ logo_display_mode: next });
    } catch {
      setMode(previous);
      setError(t("settings.saveFailed"));
    } finally {
      setSaving(false);
    }
  }

  if (mode === null) {
    return <SkeletonBlock className="h-24" />;
  }

  return (
    <section className="rounded-xl border border-border bg-surface p-6 shadow-card">
      <h2 className="font-semibold">{t("settings.title")}</h2>
      <p className="mt-1 text-sm text-text-secondary">{t("settings.logoMode")}</p>
      <div className="mt-4 flex flex-wrap gap-3" role="radiogroup" aria-label={t("settings.logoMode")}>
        {LOGO_MODES.map(({ value, labelKey }) => {
          const selected = value === mode;
          return (
            <button
              key={value}
              type="button"
              role="radio"
              aria-checked={selected}
              disabled={saving}
              onClick={() => handleSelect(value)}
              className={`flex items-center gap-2 rounded-[10px] border px-4 py-2.5 text-sm font-medium transition-colors disabled:opacity-60 ${
                selected
                  ? "border-primary bg-primary-soft text-primary"
                  : "border-border text-text-secondary hover:bg-muted hover:text-primary"
              }`}
            >
              <LogoMark size={18} />
              <span>{t(labelKey)}</span>
            </button>
          );
        })}
      </div>
      {error && (
        <p role="alert" className="mt-3 text-sm text-danger">
          {error}
        </p>
      )}
    </section>
  );
}
