"use client";

import { useI18n } from "@/lib/i18n";

/** Catatan kaki — credit pembuat (permintaan user; teks statis semua bahasa). */
export function FooterNote() {
  const { t } = useI18n();
  return <p className="text-center text-xs text-text-secondary">{t("footer.credit")}</p>;
}
