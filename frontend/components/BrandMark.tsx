"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

import { getAppConfig } from "@/lib/api";
import { LogoMark } from "@/components/LogoMark";
import type { LogoDisplayMode } from "@/types";

/**
 * Brand di header — mode tampilannya configurable admin (keputusan D37):
 * `text` = nama teks saja (default), `text_logo` = teks + logo, `logo` = logo saja.
 * Nilai dibaca dari `GET /api/config`; gagal ambil (backend offline) jatuh ke
 * default `text` agar header selalu render.
 */
export function BrandMark() {
  const [mode, setMode] = useState<LogoDisplayMode>("text");

  useEffect(() => {
    let aktif = true;
    getAppConfig()
      .then((config) => {
        if (aktif) setMode(config.logo_display_mode);
      })
      .catch(() => {
        // Backend offline — tetap tampilkan brand teks.
      });
    return () => {
      aktif = false;
    };
  }, []);

  const showLogo = mode === "logo" || mode === "text_logo";
  const showText = mode === "text" || mode === "text_logo";

  return (
    <Link href="/" className="flex items-center gap-2.5">
      {showLogo && <LogoMark size={34} className="shrink-0 text-primary" />}
      {showText && (
        <span className="flex items-baseline gap-3">
          <span className="text-xl font-bold text-primary">SawtQari</span>
          <span className="font-arabic text-lg text-text-secondary" dir="rtl" lang="ar">
            صوت القارئ
          </span>
        </span>
      )}
    </Link>
  );
}
