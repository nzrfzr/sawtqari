"use client";

import { HistoryExplorer } from "@/components/HistoryExplorer";
import { PageHeader } from "@/components/ui/PageHeader";
import { useI18n } from "@/lib/i18n";

/** Halaman riwayat recognition (planning.md Fase 4; data dari api.md §5). */
export default function HistoryPage() {
  const { t } = useI18n();
  return (
    <div className="space-y-6">
      <PageHeader title={t("history.title")} />
      <HistoryExplorer />
    </div>
  );
}
